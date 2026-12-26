#!/usr/bin/env python3
"""Autonomous editorial stage-handoff CLI for plain writing.

Manages `.plain-writing/runs/{YMD}-{id}-{slug}/` directories, stage files
(`00-brief.md`, `10-pitch.md`, `20-draft.md`, `30-edit-review.md`, `40-final.md`),
and append-only `events.jsonl` handoff logs. Uses Python standard library only.

Exit code: 0 = success, 2 = usage, run, or checker error.
`stage review` and `done` return the check_style.py code, so 1 = style violations.
"""
import argparse
import json
import re
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

STAGE_FILES = {
    "brief": "00-brief.md",
    "pitch": "10-pitch.md",
    "draft": "20-draft.md",
    "review": "30-edit-review.md",
    "final": "40-final.md",
}

PITCH_NARRATIVE = "# Pitch & Outline\n\n- Angle:\n- Tone:\n- Scenes / Sections:\n"
PITCH_NOTICE_GUIDE = "# Pitch & Outline\n\n- Main takeaway / Task:\n- Person & Reader:\n- Fact / Step list:\n"
PITCH_SPEC = "# Pitch & Outline\n\n- Endpoint & Actors:\n- Rules, limits and errors:\n- Test cases:\n- Open questions:\n"

PITCH_TEMPLATES = {
    "essay": PITCH_NARRATIVE,
    "tech-blog": PITCH_NARRATIVE,
    "common": PITCH_NOTICE_GUIDE,
    "user-guide": PITCH_NOTICE_GUIDE,
    "api-design": PITCH_SPEC,
}

SCRIPT_ROOT = Path(__file__).resolve().parent.parent


def _extract_review_lens(md_text):
    """Extract checklist bullets from a markdown file's `## Review lens` section."""
    m = re.search(r"^##\s+Review lens\s*\n(.*?)(?=^##\s|\Z)", md_text, flags=re.I | re.M | re.S)
    if not m:
        return ""
    items = []
    for line in m.group(1).splitlines():
        stripped = line.strip()
        if not stripped.startswith("- "):
            continue
        m_bold = re.match(r"^\-\s+\*\*(.+?)\*\*\s*(.*)", stripped)
        if m_bold:
            label = m_bold.group(1).replace("`", "")
            item = f"- [ ] {label} {m_bold.group(2)}".rstrip()
        else:
            item = "- [ ] " + stripped[2:]
        items.append(item)
    return ("\n".join(items) + "\n") if items else ""


def load_review_lens(doc_type):
    """Load the `## Review lens` checklist for doc_type from doc-types/ or SKILL.md."""
    candidates = [
        SCRIPT_ROOT / "doc-types" / f"{doc_type}.md",
        SCRIPT_ROOT.parent / f"agent-plain-writing-{doc_type}" / "SKILL.md",
        SCRIPT_ROOT / "SKILL.md",
    ]
    for path in candidates:
        if path.is_file():
            lens = _extract_review_lens(path.read_text(encoding="utf-8"))
            if lens:
                return lens
    return ""


STAGE_TEMPLATES = {
    "00-brief.md": "# Brief\n\n- Audience:\n- Goal:\n- Facts and constraints:\n",
    "10-pitch.md": PITCH_TEMPLATES["common"],
    "20-draft.md": "",
    "30-edit-review.md": "# Editorial Self-Review\n\n## Review Lens\n\n\n## Editorial Notes\n\n",
    "40-final.md": "",
}


def get_stage_templates(doc_type):
    """Return stage file templates tailored to doc_type."""
    templates = dict(STAGE_TEMPLATES)
    templates["10-pitch.md"] = PITCH_TEMPLATES[doc_type]
    lens = load_review_lens(doc_type)
    templates["30-edit-review.md"] = (
        f"# Editorial Self-Review\n\n## Review Lens\n\n{lens}\n## Editorial Notes\n\n"
    )
    return templates


LANG_DIR = SCRIPT_ROOT / "languages"
WORK_REL = Path(".plain-writing")
RUNS_REL = WORK_REL / "runs"


def available_langs():
    return sorted(p.parent.name for p in LANG_DIR.glob("*/profile.json"))


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sanitize_slug(slug):
    cleaned = re.sub(r"[^a-z0-9-]+", "-", slug.lower()).strip("-")
    return cleaned or "draft"


def append_event(run_dir, payload):
    events_path = run_dir / "events.jsonl"
    with events_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, ensure_ascii=False) + "\n")


def read_events(run_dir):
    events_path = run_dir / "events.jsonl"
    if not events_path.is_file():
        return []
    events = []
    for lineno, line in enumerate(events_path.read_bytes().splitlines(), start=1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:  # covers broken JSON and broken UTF-8
            event = None
        if not isinstance(event, dict):
            print(f"Broken event in {events_path}, line {lineno}", file=sys.stderr)
            sys.exit(2)
        events.append(event)
    return events


def resolve_run_dir(target, root=None):
    p = Path(target)
    if p.is_dir() and (p / "events.jsonl").is_file():
        return p.resolve()
    base = (Path(root) if root else Path.cwd()) / RUNS_REL
    if not base.is_dir():
        return None
    direct = base / target
    resolved_direct = direct.resolve()
    if resolved_direct.is_relative_to(base.resolve()) and resolved_direct.is_dir() and (resolved_direct / "events.jsonl").is_file():
        return resolved_direct
    matches = [d for d in sorted(base.iterdir()) if d.is_dir() and target in d.name and (d / "events.jsonl").is_file()]
    if len(matches) == 1:
        return matches[0].resolve()
    return None


def has_text(path):
    """Return True when the file holds text. Otherwise print the path to stderr."""
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return False
    if not path.read_bytes().decode("utf-8-sig", errors="replace").strip():
        print(f"File is empty: {path}", file=sys.stderr)
        return False
    return True


def run_style_check(target_file, lang, doc_type, non_tech=False, short_brief=False, config=None):
    checker = Path(__file__).resolve().parent / "check_style.py"
    cmd = [sys.executable, str(checker), str(target_file), "--lang", lang, "--type", doc_type]
    if non_tech:
        cmd.append("--non-tech")
    if short_brief:
        cmd.append("--short-brief")
    if config:
        cmd.extend(["--config", str(config)])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    output = (proc.stdout + ("\n" + proc.stderr if proc.stderr else "")).strip()
    return proc.returncode, output


def cmd_new(args):
    slug = sanitize_slug(args.slug)
    if args.no_run:
        info = {"mode": "no-run", "slug": slug, "lang": args.lang, "type": args.doc_type}
        print(json.dumps(info) if args.json else f"no-run: slug={slug} lang={args.lang} type={args.doc_type}")
        return 0

    root = Path(args.root) if args.root else Path.cwd()
    ymd = datetime.now(timezone.utc).strftime("%Y%m%d")
    run_id = uuid.uuid4().hex[:8]
    run_name = f"{ymd}-{run_id}-{slug}"
    run_dir = root / RUNS_REL / run_name
    run_dir.mkdir(parents=True, exist_ok=True)
    gitignore = root / WORK_REL / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text("*\n", encoding="utf-8")

    for filename, template in get_stage_templates(args.doc_type).items():
        (run_dir / filename).write_text(template, encoding="utf-8")

    append_event(run_dir, {
        "ts": utc_now(),
        "event": "run_created",
        "run": run_name,
        "slug": slug,
        "lang": args.lang,
        "type": args.doc_type,
        "stage": "brief",
    })

    if args.json:
        print(json.dumps({"run": run_name, "path": str(run_dir), "lang": args.lang, "type": args.doc_type}))
    else:
        print(str(run_dir))
    return 0


def review_without_run(args):
    """Check --file and return the checker code. Write no file and no event."""
    missing = [name for name, value in
               (("--file", args.file), ("--lang", args.lang), ("--type", args.doc_type)) if not value]
    if missing:
        print(f"stage review --no-run needs {', '.join(missing)}", file=sys.stderr)
        return 2
    target = Path(args.file)
    if not has_text(target):
        return 2
    rc, out = run_style_check(
        target, args.lang, args.doc_type,
        non_tech=args.non_tech,
        short_brief=args.short_brief,
        config=args.config,
    )
    if args.json:
        print(json.dumps({"mode": "no-run", "stage": "review", "check_exit": rc, "check_output": out}))
    else:
        print(out)
    return rc


def cmd_stage(args):
    if args.no_run and args.stage_name == "review":
        return review_without_run(args)
    if args.no_run:
        print(json.dumps({"mode": "no-run", "stage": args.stage_name}) if args.json else f"no-run: stage={args.stage_name}")
        return 0

    run_dir = resolve_run_dir(args.run, args.root)
    if run_dir is None:
        print(f"Run not found: {args.run}", file=sys.stderr)
        return 2

    events = read_events(run_dir)
    meta = events[0] if events else {}
    lang = args.lang or meta.get("lang", "en")
    doc_type = args.doc_type or meta.get("type", "common")
    stage_file = STAGE_FILES[args.stage_name]

    event = {
        "ts": utc_now(),
        "event": "stage_handoff",
        "stage": args.stage_name,
        "file": stage_file,
    }
    if args.note:
        event["note"] = args.note

    rc, out = 0, None
    if args.stage_name == "review" or args.check:
        target = Path(args.file) if args.file else (run_dir / STAGE_FILES["draft"])
        if not has_text(target):
            return 2
        rc, out = run_style_check(
            target, lang, doc_type,
            non_tech=args.non_tech,
            short_brief=args.short_brief,
            config=args.config,
        )
        event["check_exit"] = rc
        review_path = run_dir / STAGE_FILES["review"]
        existing = review_path.read_text(encoding="utf-8") if review_path.is_file() else ""
        marker = "## Style Check"
        base = existing.split(marker)[0].rstrip()
        section = f"{base}\n\n{marker}\n\nExit code: {rc}\n\n```text\n{out}\n```\n"
        review_path.write_text(section.lstrip("\n"), encoding="utf-8")

    append_event(run_dir, event)
    if args.json:
        print(json.dumps(event if out is None else {**event, "check_output": out}))
    else:
        if out is not None:
            print(out)
        print(f"stage={args.stage_name} file={stage_file}")
    return rc


def cmd_status(args):
    run_dir = resolve_run_dir(args.run, args.root)
    if run_dir is None:
        print(f"Run not found: {args.run}", file=sys.stderr)
        return 2

    events = read_events(run_dir)
    meta = events[0] if events else {}
    stages = [e["stage"] for e in events if e.get("stage")]
    done = any(e.get("event") == "run_done" for e in events)
    info = {
        "run": run_dir.name,
        "path": str(run_dir),
        "lang": meta.get("lang"),
        "type": meta.get("type"),
        "current_stage": stages[-1] if stages else None,
        "done": done,
        "events": len(events),
    }
    if args.json:
        print(json.dumps(info))
    else:
        print(f"run={info['run']} lang={info['lang']} type={info['type']} stage={info['current_stage']} done={info['done']} events={info['events']}")
    return 0


def cmd_done(args):
    if args.no_run:
        print(json.dumps({"mode": "no-run", "event": "run_done"}) if args.json else "no-run: done")
        return 0

    run_dir = resolve_run_dir(args.run, args.root)
    if run_dir is None:
        print(f"Run not found: {args.run}", file=sys.stderr)
        return 2

    created = next((e for e in read_events(run_dir) if e.get("event") == "run_created"), {})
    if not created.get("lang") or not created.get("type"):
        print(f"No run_created event with a language and type in {run_dir / 'events.jsonl'}", file=sys.stderr)
        return 2
    final = run_dir / STAGE_FILES["final"]
    if not has_text(final):
        return 2
    rc, out = run_style_check(
        final, created["lang"], created["type"],
        non_tech=args.non_tech,
        short_brief=args.short_brief,
        config=args.config,
    )
    if rc != 0:
        print(out, file=sys.stderr)
        return rc

    event = {
        "ts": utc_now(),
        "event": "run_done",
        "stage": "final",
        "file": STAGE_FILES["final"],
    }
    if args.note:
        event["note"] = args.note

    append_event(run_dir, event)
    if args.json:
        print(json.dumps({**event, "check_output": out}))
    else:
        print(f"done={run_dir.name}")
    return 0


def build_parser():
    ap = argparse.ArgumentParser(description="Autonomous editorial stage-handoff CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_new = sub.add_parser("new", help="Create a new writing run")
    p_new.add_argument("--slug", required=True, help="Short run slug")
    p_new.add_argument("--lang", required=True, choices=available_langs(), help="Language code")
    p_new.add_argument("--type", dest="doc_type", default="common", choices=list(PITCH_TEMPLATES),
                       help="Document type")
    p_new.add_argument("--root", default=None, help="Workspace root (default: cwd)")
    p_new.add_argument("--no-run", action="store_true", help="Skip creating run directory and logs")
    p_new.add_argument("--json", action="store_true", help="Output JSON")

    p_stage = sub.add_parser("stage", help="Record a stage handoff and optionally run style check")
    p_stage.add_argument("run", help="Run directory path, folder name, or ID")
    p_stage.add_argument("stage_name", choices=list(STAGE_FILES), help="Stage name")
    p_stage.add_argument("--note", default=None, help="Handoff note")
    p_stage.add_argument("--check", action="store_true", help="Run check_style.py")
    p_stage.add_argument("--file", default=None, help="Target file for check_style.py")
    p_stage.add_argument("--lang", default=None, choices=available_langs(), help="Override language")
    p_stage.add_argument("--type", dest="doc_type", default=None, choices=list(PITCH_TEMPLATES), help="Override document type")
    p_stage.add_argument("--non-tech", action="store_true", help="Pass --non-tech to check_style.py")
    p_stage.add_argument("--short-brief", action="store_true", help="Pass --short-brief to check_style.py")
    p_stage.add_argument("--config", default=None, help="Pass --config to check_style.py")
    p_stage.add_argument("--root", default=None, help="Workspace root (default: cwd)")
    p_stage.add_argument("--no-run", action="store_true",
                         help="Write no file and no log. `review` still checks --file (needs --lang and --type)")
    p_stage.add_argument("--json", action="store_true", help="Output JSON")

    p_status = sub.add_parser("status", help="Show run status")
    p_status.add_argument("run", help="Run directory path, folder name, or ID")
    p_status.add_argument("--root", default=None, help="Workspace root (default: cwd)")
    p_status.add_argument("--json", action="store_true", help="Output JSON")

    p_done = sub.add_parser("done", help="Check 40-final.md and mark the run complete when it is clean")
    p_done.add_argument("run", help="Run directory path, folder name, or ID")
    p_done.add_argument("--note", default=None, help="Completion note")
    p_done.add_argument("--non-tech", action="store_true", help="Pass --non-tech to check_style.py")
    p_done.add_argument("--short-brief", action="store_true", help="Pass --short-brief to check_style.py")
    p_done.add_argument("--config", default=None, help="Pass --config to check_style.py")
    p_done.add_argument("--root", default=None, help="Workspace root (default: cwd)")
    p_done.add_argument("--no-run", action="store_true", help="Do nothing: no check and no log")
    p_done.add_argument("--json", action="store_true", help="Output JSON")

    return ap


def main():
    args = build_parser().parse_args()
    handlers = {
        "new": cmd_new,
        "stage": cmd_stage,
        "status": cmd_status,
        "done": cmd_done,
    }
    return handlers[args.cmd](args)


if __name__ == "__main__":
    try:
        code = main()
    except Exception as exc:
        print(f"Run error, not a style violation: {type(exc).__name__}: {exc}", file=sys.stderr)
        code = 2
    sys.exit(code)
