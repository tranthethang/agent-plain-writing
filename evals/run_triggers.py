#!/usr/bin/env python3
"""Check which skill a request loads when it names none.

This module uses Python standard library modules only.

Usage:
    python3 evals/run_triggers.py --model <full model id> --run v3
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import sys
import time
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
REQUESTS = EVALS_DIR / "triggers.json"

sys.path.insert(0, str(EVALS_DIR))
import run_arms  # noqa: E402


def is_hit(expect, chosen):
    """A `none` request is a hit when no plain-writing skill loads."""
    if expect == "none":
        return not chosen.startswith(run_arms.SKILL_PREFIX)
    return chosen == expect


def run_one(request, skills, model, max_budget_usd, timeout):
    """Send one request. Stop at the first skill that loads, or when the reply ends."""
    started = time.time()
    row = {"id": request["id"], "expect": request["expect"], "cost_usd": None}
    try:
        chosen, finished = "none", False
        with run_arms.claude_stream(request["request"], skills, model, max_budget_usd, timeout) as events:
            for event in events:
                names = run_arms.loaded_skill(event)
                if names:
                    chosen, finished = names[0], True
                    # The call stops here, so there is no cost. Keep the tokens for an estimate.
                    row["usage"] = event.get("message", {}).get("usage")
                    break
                if event.get("type") == "result":
                    row["cost_usd"] = event.get("total_cost_usd")
                    if event.get("is_error"):
                        raise RuntimeError(f"failed result: {event.get('subtype')}")
                    finished = True
        if not finished:
            raise RuntimeError("no result event")
        row.update(status="ok", chosen=chosen, hit=is_hit(request["expect"], chosen))
    except run_arms.IsolationError:
        raise
    except (OSError, RuntimeError) as exc:
        row.update(status="error", error=str(exc))
    row["seconds"] = round(time.time() - started, 1)
    return row


def summarize(results):
    """Report the hit rate for each expected skill. Failed calls do not count in a rate."""
    groups = {}
    for row in results:
        group = groups.setdefault(row["expect"], {"calls": 0, "hits": 0, "errors": 0, "wrong": {}})
        if row["status"] != "ok":
            group["errors"] += 1
            continue
        group["calls"] += 1
        group["hits"] += row["hit"]
        if not row["hit"]:
            group["wrong"][row["chosen"]] = group["wrong"].get(row["chosen"], 0) + 1
    for name, group in groups.items():
        group["hit_rate"] = round(group["hits"] / group["calls"], 3) if group["calls"] else None
        if name == "none":
            group["false_triggers"] = group["calls"] - group["hits"]
    return groups


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Run the trigger eval.")
    parser.add_argument("--model", required=True, help="Full model ID.")
    parser.add_argument("--run", required=True, help="Folder under evidence/.")
    parser.add_argument("--ids", nargs="+", help="Request ids (default: all).")
    parser.add_argument("--skills", default=str(run_arms.ROOT / "skills"), help="Skills folder.")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--max-budget-usd", type=float, default=0.5, help="Cap for one call.")
    parser.add_argument("--timeout", type=int, default=600, help="Seconds for one call.")
    parser.add_argument("--dry-run", action="store_true", help="List planned calls and make none.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        if not args.model.startswith("claude-"):
            raise ValueError(f"--model needs a full model ID, not {args.model!r}")
        requests = json.loads(REQUESTS.read_text(encoding="utf-8"))
        if args.ids:
            unknown = set(args.ids) - {r["id"] for r in requests}
            if unknown:
                raise ValueError(f"No such request: {', '.join(sorted(unknown))}")
            requests = [r for r in requests if r["id"] in args.ids]
        skills = str(Path(args.skills).resolve())
        version = run_arms.skill_version(skills)
        run_dir = run_arms.resolve_run_dir(args.run)
        path = run_dir / "triggers.json"
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {
            "model": args.model, "results": [],
        }
        if data["model"] != args.model:
            raise ValueError(f"This run used {data['model']}. Pick a new --run for {args.model}.")
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    done = {(r["id"], r["repeat"]): r for r in data["results"] if r["status"] == "ok"}
    planned = [(q, n) for q in requests for n in range(1, args.repeats + 1) if (q["id"], n) not in done]
    if args.dry_run:
        for request, repeat in planned:
            print(f"call: {request['id']}.{repeat}")
        print(f"{len(planned)} call(s) with {args.model} to evidence/{args.run}/triggers.json")
        return 0

    run_dir.mkdir(parents=True, exist_ok=True)
    data.update(claude_version=run_arms.claude_version(), skill_version=version, git_commit=run_arms.git_commit())
    results = {(r["id"], r["repeat"]): r for r in data["results"]}

    def save():
        data["results"] = [results[k] for k in sorted(results)]
        data["summary"] = summarize(data["results"])
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {
            pool.submit(run_one, q, skills, args.model, args.max_budget_usd, args.timeout): n
            for q, n in planned
        }
        try:
            for future in as_completed(futures):
                row = future.result()
                row["repeat"] = futures[future]
                results[(row["id"], row["repeat"])] = row
                save()
                print(f"{row['status']}: {row['id']}.{row['repeat']} {row.get('chosen') or row.get('error')}")
        except run_arms.IsolationError as exc:
            for future in futures:
                future.cancel()
            print(f"Error: {exc}", file=sys.stderr)
            return 2
    save()
    print(json.dumps(data["summary"], indent=2))
    return 1 if any(r["status"] != "ok" for r in data["results"]) else 0


if __name__ == "__main__":
    sys.exit(main())
