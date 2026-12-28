#!/usr/bin/env python3
"""Compare the two arms of a run, pair by pair and blind.

This module uses Python standard library modules only.

Usage:
    python3 evals/judge_pairs.py --run v3/pilot --model <full model id>
    python3 evals/judge_pairs.py --run v3 --human sheet     # before you read any result
    python3 evals/judge_pairs.py --run v3 --human score     # after you fill the sheet
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
TEMPLATE = EVALS_DIR / "judge-prompt.md"
THRESHOLDS = EVALS_DIR / "thresholds.json"

sys.path.insert(0, str(EVALS_DIR))
import run_arms  # noqa: E402
from score import strip_trailing_report  # noqa: E402

LISTS = ("claims_a", "claims_b", "missing_a", "missing_b")

# What a type allows on purpose, so the judge does not count it as an error.
TYPE_NOTES = {
    "essay": "- This is a personal essay. Implied detail and the narrator's inner thoughts are allowed. Do not list them.\n",
}


def load_case(name, cases_dir=run_arms.CASES_DIR):
    path = Path(cases_dir) / f"{name}.md"
    case = run_arms.load_case(path)
    case["facts"] = run_arms.extract_section(path.read_text(encoding="utf-8"), "Facts")
    return case


def render_prompt(case, text_a, text_b, template=None):
    values = {
        "TYPE_NOTE": TYPE_NOTES.get(case["type"], ""),
        "AUDIENCE": case["audience"],
        "BRIEF": case["brief"],
        "FACTS": case["facts"],
        "A": text_a.strip(),
        "B": text_b.strip(),
    }
    template = TEMPLATE.read_text(encoding="utf-8") if template is None else template
    # One pass, so a `{{...}}` inside an output is never expanded.
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)


def parse_reply(reply):
    """Return the judge's JSON object, or raise ValueError."""
    body = re.sub(r"\A```(?:json)?\s*|\s*```\Z", "", reply.strip())
    data = json.loads(body)
    if not isinstance(data, dict) or data.get("winner") not in ("A", "B", "tie"):
        raise ValueError("winner must be A, B or tie")
    for key in LISTS:
        if not isinstance(data.get(key), list):
            raise ValueError(f"{key} must be a list")
    return data


def call_judge(prompt, model, max_budget_usd=1.0, timeout=600):
    """Ask the judge once, in an empty temp folder with no tools. Return (reply, cost)."""
    with tempfile.TemporaryDirectory(prefix="apw-judge-") as root:
        cmd = [
            "claude", "-p", prompt,
            "--model", model,
            "--setting-sources", "project",
            "--strict-mcp-config",
            "--no-session-persistence",
            "--max-budget-usd", str(max_budget_usd),
            "--output-format", "stream-json", "--verbose",
            "--tools", "",
        ]
        proc = subprocess.run(
            cmd, cwd=root, env=run_arms.child_env(root), stdin=subprocess.DEVNULL,
            capture_output=True, encoding="utf-8", timeout=timeout,
        )
    result = None
    for line in proc.stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            run_arms.check_isolation(event, "none")
        elif event.get("type") == "result":
            result = event
    if proc.returncode != 0 or result is None or result.get("is_error"):
        raise RuntimeError(f"judge call failed: exit {proc.returncode} {proc.stderr.strip()[-300:]}")
    return result.get("result") or "", result.get("total_cost_usd") or 0.0


def judge_order(case, texts, arm_a, arm_b, model, max_budget_usd=1.0):
    """Judge one order of a pair, with one retry. Map A and B back to the arms."""
    prompt = render_prompt(case, texts[arm_a], texts[arm_b])
    out = {"a": arm_a, "b": arm_b, "cost_usd": 0.0}
    for _ in range(2):
        try:
            reply, cost = call_judge(prompt, model, max_budget_usd)
            out["cost_usd"] += cost
            data = parse_reply(reply)
        except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
            if isinstance(exc, run_arms.IsolationError):
                raise
            out["status"], out["error"] = "error", str(exc)[:300]
            continue
        out.pop("error", None)
        out.update(
            status="ok",
            winner={"A": arm_a, "B": arm_b, "tie": "tie"}[data["winner"]],
            claims={arm_a: data["claims_a"], arm_b: data["claims_b"]},
            missing={arm_a: data["missing_a"], arm_b: data["missing_b"]},
            reason=data.get("reason", ""),
        )
        break
    return out


def pair_order(seed, key, baseline, candidate):
    """Pick which arm is A first. The same seed gives the same choice."""
    arms = [baseline, candidate]
    random.Random(f"{seed}:{key}").shuffle(arms)
    return arms


def judge_pair(case, texts, key, baseline, candidate, model, seed, max_budget_usd=1.0):
    first, second = pair_order(seed, key, baseline, candidate)
    orders = [
        judge_order(case, texts, first, second, model, max_budget_usd),
        judge_order(case, texts, second, first, model, max_budget_usd),
    ]
    if any(o["status"] != "ok" for o in orders):
        return {"orders": orders, "result": "error", "disagree": False}
    winners = {o["winner"] for o in orders}
    return {
        "orders": orders,
        "result": winners.pop() if len(winners) == 1 else "tie",
        "disagree": orders[0]["winner"] != orders[1]["winner"],
    }


def visible_text(text):
    """Drop what a reader never sees and what can name the arm: the report and HTML comments.

    A comment inside a code fence is visible, so it stays."""
    return re.sub(r"(^```.*?^```)|\n*<!--.*?-->", lambda m: m.group(1) or "",
                  strip_trailing_report(text), flags=re.M | re.S)


def find_pairs(run_dir, baseline, candidate):
    """Return (pairs, excluded). A pair needs a valid output from both arms."""
    meta = json.loads((Path(run_dir) / "run-meta.json").read_text(encoding="utf-8"))
    groups = {}
    for name, info in meta["outputs"].items():
        if info["arm"] in (baseline, candidate):
            groups.setdefault((info["case"], info["repeat"]), {})[info["arm"]] = (name, info["status"])
    pairs, excluded = [], []
    for (case, repeat), arms in sorted(groups.items()):
        key = f"{case}.{repeat}"
        if all(arms.get(a, ("", ""))[1] == "ok" for a in (baseline, candidate)):
            texts = {
                a: visible_text((Path(run_dir) / arms[a][0]).read_text(encoding="utf-8"))
                for a in (baseline, candidate)
            }
            pairs.append({"key": key, "case": case, "repeat": repeat, "texts": texts})
        else:
            excluded.append(key)
    return pairs, excluded


def group_of(case_name, case_type):
    """Reply rewrite cases are reported apart from other `common` cases."""
    return "common-rewrite" if case_name.startswith("common-rewrite-") else case_type


def load_thresholds():
    return json.loads(THRESHOLDS.read_text(encoding="utf-8"))


def verdict(row, baseline, candidate, rules):
    """Apply the committed thresholds to one skill's counts, in their stated order."""
    wins, losses, ties = row["wins"], row["losses"], row["ties"]
    if not wins + losses + ties:
        return None
    if ties > rules["max_tie_share"] * (wins + losses + ties):
        return "revise"
    more_errors = row["claim_errors"][candidate] > row["claim_errors"][baseline]
    if losses > wins or (more_errors and wins <= losses):
        return "reconsider"
    part, whole = rules["keep_min_win_share"]
    if wins > losses and wins * whole >= part * (wins + losses) and not more_errors:
        return "keep"
    return "revise"


def by_skill(groups, baseline, candidate, rules):
    """Merge the reply rewrite pairs into `common`, then give each skill its result."""
    skills = {}
    for group, row in groups.items():
        name = "common" if group == "common-rewrite" else group
        total = skills.setdefault(name, {
            "wins": 0, "losses": 0, "ties": 0, "errors": 0,
            "claim_errors": {baseline: 0, candidate: 0},
        })
        for key in ("wins", "losses", "ties", "errors"):
            total[key] += row[key]
        for arm in (baseline, candidate):
            total["claim_errors"][arm] += row["claim_errors"][arm]
    for total in skills.values():
        total["result"] = verdict(total, baseline, candidate, rules)
    return skills


def aggregate(judgments, baseline, candidate, excluded=()):
    """Count results for each skill. `wins` and `losses` are the candidate arm's."""
    groups = {}
    for pair in judgments.values():
        row = groups.setdefault(pair["group"], {
            "pairs": 0, "wins": 0, "losses": 0, "ties": 0, "errors": 0, "order_disagreements": 0,
            "claim_errors": {baseline: 0, candidate: 0}, "missing_facts": {baseline: 0, candidate: 0},
        })
        row["pairs"] += 1
        if pair["result"] == "error":
            row["errors"] += 1
            continue
        row[{candidate: "wins", baseline: "losses", "tie": "ties"}[pair["result"]]] += 1
        row["order_disagreements"] += pair["disagree"]
        # The mean of the two orders, so one output is not counted twice.
        for arm in (baseline, candidate):
            for total, field in (("claim_errors", "claims"), ("missing_facts", "missing")):
                row[total][arm] += sum(len(o[field][arm]) for o in pair["orders"]) / 2
    return {
        "baseline": baseline, "candidate": candidate, "groups": groups,
        "skills": by_skill(groups, baseline, candidate, load_thresholds()),
        "excluded_pairs": list(excluded),
    }


def sample_pairs(pairs, size, seed):
    """Pick `size` pairs, taking the skills in turn so each one is covered."""
    rng = random.Random(f"{seed}:human")
    by_type = {}
    for pair in pairs:
        by_type.setdefault(load_case(pair["case"])["type"], []).append(pair)
    queues = [rng.sample(v, len(v)) for _, v in sorted(by_type.items())]
    picked = []
    while len(picked) < size and any(queues):
        picked += [q.pop() for q in queues if q]
    picked = picked[:max(size, len(queues))]
    rng.shuffle(picked)
    return picked


def write_sheet(run_dir, pairs, baseline, candidate, size, seed):
    sheet, key_path = Path(run_dir) / "human-sheet.md", Path(run_dir) / "human-key.json"
    if sheet.exists():
        raise ValueError(f"{sheet} exists. It may hold your answers, so it is not replaced.")
    picked = sample_pairs(pairs, size, seed)
    lines = [
        "# Blind comparison sheet",
        "",
        "For each item, write `A`, `B` or `tie` after `Winner N:`. Pick the version that serves the reader better.",
        "After `Reason N (optional):` you can say why in a few words. The score ignores this line.",
        "Do not open `human-key.json` or any judge result before you finish.",
        "",
    ]
    key = {}
    for number, pair in enumerate(picked, 1):
        case = load_case(pair["case"])
        arms = pair_order(f"{seed}:sheet", pair["key"], baseline, candidate)
        key[str(number)] = {"pair": pair["key"], "A": arms[0], "B": arms[1]}
        lines += [f"---\n\n# Item {number}", "", "## Reader", "", case["audience"], "", "## Brief", "", case["brief"], "",
                  "## Answer key", "", case["facts"], "", "## Version A", "", pair["texts"][arms[0]].strip(), "",
                  "## Version B", "", pair["texts"][arms[1]].strip(), "", f"Winner {number}: ", f"Reason {number} (optional): ", ""]
    sheet.write_text("\n".join(lines), encoding="utf-8")
    key_path.write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    return sheet, key_path


def score_sheet(run_dir, judgments):
    """Compare the filled sheet with the judge."""
    run_dir = Path(run_dir)
    key = json.loads((run_dir / "human-key.json").read_text(encoding="utf-8"))
    text = (run_dir / "human-sheet.md").read_text(encoding="utf-8")
    answers = dict(re.findall(r"^Winner (\d+):[ \t]*(\S*)[ \t]*$", text, flags=re.M))
    rows, unanswered = [], []
    for number, entry in key.items():
        answer = answers.get(number, "").strip("`*.").lower()
        judged = judgments.get(entry["pair"], {}).get("result")
        if answer not in ("a", "b", "tie") or judged in (None, "error"):
            unanswered.append(number)
            continue
        human = "tie" if answer == "tie" else entry[answer.upper()]
        rows.append({"item": number, "pair": entry["pair"], "human": human, "judge": judged})
    agreed = sum(r["human"] == r["judge"] for r in rows)
    floor = load_thresholds()["min_human_agreement"]
    return {
        "compared": len(rows),
        "agreed": agreed,
        "agreement": round(agreed / len(rows), 3) if rows else None,
        "judge_reliable": agreed >= floor * len(rows) if rows else None,
        "not_compared": unanswered,
        "items": rows,
    }


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Judge the two arms of a run, blind.")
    parser.add_argument("--run", required=True, help="Folder under evidence/.")
    parser.add_argument("--model", help="Full judge model ID.")
    parser.add_argument("--baseline", default="none", help="Arm label (default: none).")
    parser.add_argument("--candidate", default="skills", help="Arm label (default: skills).")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--max-budget-usd", type=float, default=1.0, help="Cap for one call.")
    parser.add_argument("--human", choices=("sheet", "score"), help="Make or score the human blind sheet.")
    parser.add_argument("--sample", type=int, default=10, help="Pairs on the human sheet.")
    parser.add_argument("--langs", nargs="+", choices=("vi", "en", "ja"),
                        help="Languages on the human sheet (default: all). Only with --human sheet.")
    parser.add_argument("--dry-run", action="store_true", help="List planned calls and make none.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        if args.langs and args.human != "sheet":
            raise ValueError("--langs works only with --human sheet. It does not filter the judge.")
        run_dir = run_arms.resolve_run_dir(args.run)
        judgments_path = run_dir / "judgments.json"
        data = json.loads(judgments_path.read_text(encoding="utf-8")) if judgments_path.is_file() else {
            "judge_model": args.model, "seed": args.seed, "pairs": {},
        }
        if args.human == "score":
            result = score_sheet(run_dir, data["pairs"])
            write_json(run_dir / "human-score.json", result)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        pairs, excluded = find_pairs(run_dir, args.baseline, args.candidate)
        if args.human == "sheet":
            if args.langs:
                pairs = [p for p in pairs if load_case(p["case"])["lang"] in args.langs]
                if not pairs:
                    raise ValueError(f"No pair in this run is in: {', '.join(args.langs)}.")
            sheet, key_path = write_sheet(run_dir, pairs, args.baseline, args.candidate, args.sample, args.seed)
            print(f"sheet: {sheet}\nkey (do not open yet): {key_path}")
            return 0
        if not args.model or not args.model.startswith("claude-"):
            raise ValueError("--model needs a full judge model ID")
        if (data["judge_model"], data["seed"]) != (args.model, args.seed):
            raise ValueError("This run was judged with another model or seed.")
        judged_arms = {o[side] for p in data["pairs"].values() for o in p["orders"] for side in ("a", "b")}
        if judged_arms and judged_arms != {args.baseline, args.candidate}:
            raise ValueError(f"judgments.json compares {' and '.join(sorted(judged_arms))}. "
                             "Move it away to compare other arms.")
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    planned = [p for p in pairs if data["pairs"].get(p["key"], {}).get("result") in (None, "error")]
    if args.dry_run:
        for pair in planned:
            print(f"judge: {pair['key']} (2 calls)")
        print(f"{len(planned) * 2} call(s) with {args.model}; excluded pairs: {len(excluded)}")
        return 0

    data["claude_version"] = run_arms.claude_version()
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {}
        for pair in planned:
            case = load_case(pair["case"])
            future = pool.submit(judge_pair, case, pair["texts"], pair["key"], args.baseline,
                                 args.candidate, args.model, args.seed, args.max_budget_usd)
            futures[future] = (pair, case)
        try:
            for future in as_completed(futures):
                pair, case = futures[future]
                judged = future.result()
                judged.update(case=pair["case"], repeat=pair["repeat"], group=group_of(pair["case"], case["type"]))
                data["pairs"][pair["key"]] = judged
                write_json(judgments_path, data)
                print(f"{pair['key']}: {judged['result']}")
        except run_arms.IsolationError as exc:
            for future in futures:
                future.cancel()
            print(f"Error: {exc}", file=sys.stderr)
            return 2
    summary = aggregate(data["pairs"], args.baseline, args.candidate, excluded)
    write_json(run_dir / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if any(p["result"] == "error" for p in data["pairs"].values()) else 0


if __name__ == "__main__":
    sys.exit(main())
