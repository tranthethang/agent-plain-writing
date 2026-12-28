#!/usr/bin/env python3
"""Run each eval case with and without the skills, on one model and one harness.

Every output comes from `claude -p` in a new temp folder outside the repo.
This module uses Python standard library modules only.

Usage:
    python3 evals/run_arms.py --model <full model id> --run v3/pilot --cases tech-blog-en
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import contextlib
from datetime import datetime, timezone
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS_DIR = Path(__file__).resolve().parent
CASES_DIR = EVALS_DIR / "cases"
EVIDENCE_DIR = ROOT / "evidence"

LANG_NAMES = {"vi": "Vietnamese", "en": "English", "ja": "Japanese"}
TYPES = ("tech-blog", "essay", "user-guide", "common")
SKILL_PREFIX = "agent-plain-writing-"
SKILL_NAMES = tuple(SKILL_PREFIX + t for t in TYPES)

# Both arms get the same tools. Bash runs inside the OS sandbox: it writes only in the
# temp folders, has no network, and cannot read this repo, which holds the answer keys.
TOOLS = "Skill,Read,Write,Edit,Bash"
ALLOWED_TOOLS = ("Skill", "Bash")
SETTINGS = json.dumps({"sandbox": {
    "enabled": True,
    "failIfUnavailable": True,
    "autoAllowBashIfSandboxed": True,
    "allowUnsandboxedCommands": False,
    "filesystem": {"denyRead": [str(ROOT)]},
}})

sys.path.insert(0, str(EVALS_DIR))
from score import parse_case_meta  # noqa: E402


class IsolationError(RuntimeError):
    """The harness shows skills that the arm must not have, or lacks ones it needs."""


def extract_section(case_text, heading):
    """Return the trimmed markdown body of a level-2 section."""
    pattern = rf"^##\s+{re.escape(heading)}\s*\n(.*?)(?=^##\s|\Z)"
    match = re.search(pattern, case_text, flags=re.M | re.S)
    if not match:
        raise ValueError(f"Missing required section '## {heading}' in case file.")
    return match.group(1).strip()


def load_case(case_path):
    """Read a case file: metadata, Audience and Brief. `## Facts` stays out."""
    path = Path(case_path)
    text = path.read_text(encoding="utf-8")
    meta = parse_case_meta(text)
    front = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
    return {
        "name": path.stem,
        "lang": meta["lang"],
        "type": meta["type"],
        "rewrite": bool(front and re.search(r"^mode:\s*rewrite\s*$", front.group(1), flags=re.M)),
        "audience": extract_section(text, "Audience"),
        "brief": extract_section(text, "Brief"),
    }


def select_cases(names=None, cases_dir=CASES_DIR):
    """Return the named cases, or every case, in a fixed order."""
    directory = Path(cases_dir)
    if not names:
        paths = sorted(p for p in directory.glob("*.md") if p.is_file())
    else:
        paths = [directory / f"{name}.md" for name in names]
    missing = [p.stem for p in paths if not p.is_file()]
    if missing or not paths:
        raise ValueError(f"No such case in {directory}: {', '.join(missing) or '(none)'}")
    return paths


def render_prompt(case, with_skill):
    """Build the prompt. The skill arm differs only by the line that names the skill."""
    language = f"{LANG_NAMES.get(case['lang'], case['lang'])} (`{case['lang']}`)"
    parts = []
    if with_skill:
        parts.append(f"Use the {SKILL_PREFIX}{case['type']} skill.")
    if case["rewrite"]:
        source = "reply" if case["type"] == "common" else f"{case['type']} document"
        parts += [
            f"Rewrite the {source} under Brief in plain {language}.",
            "Keep its meaning and facts. Do not add facts, numbers, or names.",
        ]
    else:
        parts += [
            f"Write a {case['type']} document in {language}.",
            "Use only the facts in the Brief below. Do not invent facts, numbers, or names.",
        ]
    parts += [
        "Put the whole document body in your final reply, in Markdown, with no preamble or commentary.",
        "",
        "## Audience",
        "",
        case["audience"],
        "",
        "## Brief",
        "",
        case["brief"],
    ]
    return "\n".join(parts).strip() + "\n"


def arm_label(arm):
    return "none" if arm == "none" else Path(arm).resolve().name


def skill_version(arm):
    if arm == "none":
        return None
    text = (Path(arm) / f"{SKILL_PREFIX}common" / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(r'^\s*version:\s*"?([^"\n]+)"?\s*$', text, flags=re.M)
    return match.group(1) if match else None


def child_env(tmp_dir):
    """Drop the calling session's variables, and keep temp files inside `tmp_dir`."""
    keep = re.compile(r"OAUTH|API_KEY|CLAUDE_CODE_USE_|CLAUDE_CONFIG_DIR")
    env = {
        k: v for k, v in os.environ.items()
        if not (k.startswith("CLAUDE") or k == "AI_AGENT") or keep.search(k)
    }
    env["TMPDIR"] = env["CLAUDE_CODE_TMPDIR"] = str(tmp_dir)
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    return env


def check_isolation(init, arm):
    found = {s for s in init.get("skills", []) if "plain-writing" in s}
    if arm == "none" and found:
        raise IsolationError(f"The arm without skills lists: {', '.join(sorted(found))}")
    if arm != "none" and not found.issuperset(SKILL_NAMES):
        missing = sorted(set(SKILL_NAMES) - found)
        raise IsolationError(f"The skill arm {arm} does not list: {', '.join(missing)}")


@contextlib.contextmanager
def claude_stream(prompt, arm, model, max_budget_usd=1.0, timeout=900):
    """Yield the events of one isolated `claude -p` call. Leaving early kills the call."""
    with tempfile.TemporaryDirectory(prefix="apw-eval-") as root:
        work, tmp = Path(root) / "work", Path(root) / "tmp"
        work.mkdir()
        tmp.mkdir()
        if arm != "none":
            shutil.copytree(arm, work / ".claude" / "skills")
        cmd = [
            "claude", "-p", prompt,
            "--model", model,
            "--setting-sources", "project",
            "--strict-mcp-config",
            "--no-session-persistence",
            "--max-budget-usd", str(max_budget_usd),
            "--output-format", "stream-json", "--verbose",
            "--tools", TOOLS,
            "--permission-mode", "acceptEdits",
            "--settings", SETTINGS,
            "--add-dir", str(tmp),
            "--allowedTools", *ALLOWED_TOOLS,
        ]
        err_path = Path(root) / "stderr.txt"
        with open(err_path, "w", encoding="utf-8") as err:
            proc = subprocess.Popen(
                cmd, cwd=work, env=child_env(tmp), stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=err, encoding="utf-8",
            )
        timer = threading.Timer(timeout, proc.kill)
        timer.start()

        def events():
            checked = False
            for line in proc.stdout:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if event.get("type") == "system" and event.get("subtype") == "init":
                    check_isolation(event, arm)
                    checked = True
                yield event
            code = proc.wait()
            if code != 0 or not checked:
                detail = err_path.read_text(encoding="utf-8", errors="replace").strip()[-500:]
                raise RuntimeError(f"claude exited {code}: {detail or 'no init event'}")

        try:
            yield events()
        finally:
            timer.cancel()
            proc.kill()
            proc.wait()
            proc.stdout.close()


def loaded_skill(event):
    """Return the skill names that an assistant event asks to load."""
    if event.get("type") != "assistant":
        return []
    content = event.get("message", {}).get("content", [])
    return [
        c.get("input", {}).get("skill", "")
        for c in content
        if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") == "Skill"
    ]


def run_one(case, arm, model, max_budget_usd, timeout):
    """Run one case in one arm. Return (text or None, metadata)."""
    started = time.time()
    meta = {
        "case": case["name"],
        "arm": arm_label(arm),
        "time": datetime.now(timezone.utc).isoformat(),
        "loaded_skills": [],
    }
    text = None
    try:
        prompt = render_prompt(case, with_skill=arm != "none")
        with claude_stream(prompt, arm, model, max_budget_usd, timeout) as events:
            for event in events:
                if event.get("type") == "system" and event.get("subtype") == "init":
                    meta["model"] = event.get("model")
                    meta["claude_version"] = event.get("claude_code_version")
                meta["loaded_skills"] += loaded_skill(event)
                if event.get("type") == "result":
                    meta["cost_usd"] = event.get("total_cost_usd")
                    # The denied commands show whether a denial kept a skill from running its checker.
                    meta["permission_denials"] = [
                        str(d.get("tool_input", {}).get("command") or d.get("tool_name"))[:300]
                        for d in event.get("permission_denials") or []
                    ]
                    if event.get("is_error") or not (event.get("result") or "").strip():
                        raise RuntimeError(f"failed result: {event.get('subtype')}")
                    text = event["result"].strip() + "\n"
        if text is None:
            raise RuntimeError("no result event")
        expected = SKILL_PREFIX + case["type"]
        loaded = expected in meta["loaded_skills"]
        meta["status"] = "ok" if (arm == "none" or loaded) else "invalid"
    except IsolationError:
        raise
    except (OSError, RuntimeError) as exc:
        text = None
        meta["status"], meta["error"] = "error", str(exc)
    meta["seconds"] = round(time.time() - started, 1)
    return text, meta


def resolve_run_dir(run_name, evidence_dir=None):
    """Return a validated run directory strictly inside evidence_dir."""
    if not run_name or Path(run_name).is_absolute():
        raise ValueError(f"Invalid --run name: {run_name!r}")
    base = Path(evidence_dir or EVIDENCE_DIR).resolve()
    candidate = (base / run_name).resolve()
    if candidate == base or not candidate.is_relative_to(base):
        raise ValueError(f"--run must stay inside {base}: {run_name!r}")
    return candidate


def git_commit():
    proc = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    return proc.stdout.strip() or None


def claude_version():
    proc = subprocess.run(["claude", "--version"], capture_output=True, text=True)
    return proc.stdout.split()[0] if proc.stdout.split() else None


def write_meta(run_dir, meta):
    (run_dir / "run-meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Run eval cases with and without the skills.")
    parser.add_argument("--model", required=True, help="Full model ID, such as claude-haiku-5-5.")
    parser.add_argument("--run", default=None, help="Folder under evidence/ (default: UTC timestamp).")
    parser.add_argument("--cases", nargs="+", default=None, help="Case names (default: all).")
    parser.add_argument("--arms", nargs="+", default=["none", str(ROOT / "skills")],
                        help="`none` or a skills folder (default: none skills).")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--max-budget-usd", type=float, default=1.0, help="Cap for one call.")
    parser.add_argument("--timeout", type=int, default=900, help="Seconds for one call.")
    parser.add_argument("--dry-run", action="store_true", help="List planned calls and make none.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        if not args.model.startswith("claude-"):
            raise ValueError(f"--model needs a full model ID, not {args.model!r}")
        arms = [a if a == "none" else str(Path(a).resolve()) for a in args.arms]
        labels = [arm_label(a) for a in arms]
        if len(set(labels)) != len(labels):
            raise ValueError(f"Arm names must differ: {', '.join(labels)}")
        versions = {arm_label(a): skill_version(a) for a in arms}
        cases = [load_case(p) for p in select_cases(args.cases)]
        run_name = args.run or datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        run_dir = resolve_run_dir(run_name)
        meta_path = run_dir / "run-meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {
            "model": args.model, "outputs": {},
        }
        if meta["model"] != args.model:
            raise ValueError(f"This run used {meta['model']}. Pick a new --run for {args.model}.")
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    planned = []
    for case in cases:
        for repeat in range(1, args.repeats + 1):
            for arm in arms:
                name = f"{case['name']}.{arm_label(arm)}.{repeat}.md"
                if (run_dir / name).exists():
                    print(f"skip: {name} (exists)")
                else:
                    planned.append((name, case, arm, repeat))

    if args.dry_run:
        for name, *_ in planned:
            print(f"call: {name}")
        print(f"{len(planned)} call(s) with {args.model} to evidence/{run_name}/")
        return 0

    run_dir.mkdir(parents=True, exist_ok=True)
    meta.update(claude_version=claude_version(), skill_versions=versions, git_commit=git_commit())
    write_meta(run_dir, meta)

    failed = 0
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {
            pool.submit(run_one, case, arm, args.model, args.max_budget_usd, args.timeout): (name, repeat)
            for name, case, arm, repeat in planned
        }
        try:
            for future in as_completed(futures):
                name, repeat = futures[future]
                text, info = future.result()
                info["repeat"] = repeat
                if text is not None:
                    (run_dir / name).write_text(text, encoding="utf-8")
                meta["outputs"][name] = info
                write_meta(run_dir, meta)
                failed += info["status"] != "ok"
                print(f"{info['status']}: {name} {info.get('error', '')}".rstrip())
        except IsolationError as exc:
            for future in futures:
                future.cancel()
            print(f"Error: {exc}", file=sys.stderr)
            return 2
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
