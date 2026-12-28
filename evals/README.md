# Run the evals

This guide shows you how to compare the `agent-plain-writing` skills with the same model without them. All cases under `cases/` use simulated data.

**Warning:** these commands call paid models. Add `--dry-run` to see the planned calls. Run `v3` had a recorded list price of $12.16.

## Before you start

- `python3 -m unittest discover -s tests` and `python3 scripts/sync_shared.py --check` both exit `0`.
- Claude Code is installed and logged in (`claude --version` works).
- You have a run folder name, such as `v4`, and two full model IDs: one to write and one to judge.
- `thresholds.json` is committed. Do not change it after you see results.

You do not need to install the skills. The runner copies them from `skills/`.

## Run an eval

1. Write one case in both arms, as a trial:
   ```bash
   python3 evals/run_arms.py --model claude-sonnet-5-6 --run <run>/pilot --cases tech-blog-messy-en
   ```
   You get `<case>.none.1.md`, `<case>.skills.1.md` and `run-meta.json`, which holds the cost of each call.

2. Write the cases you want, three times each. Without `--cases`, all 42 cases run:
   ```bash
   python3 evals/run_arms.py --model claude-sonnet-5-6 --run <run> --repeats 3
   ```
   A second run of the same command skips the files that exist.

3. Make the blind sheet, and fill it in before you read any result:
   ```bash
   python3 evals/judge_pairs.py --run <run> --human sheet --langs vi en
   ```
   Each item has a winner line and an optional reason line. The score ignores the reason. With `--langs`, list only the languages that you know well. Without it, the sheet takes pairs from all three languages.

4. Judge the pairs. You get `judgments.json` and `summary.json`:
   ```bash
   python3 evals/judge_pairs.py --run <run> --model claude-opus-5-6
   ```

5. Compare your sheet with the judge. You get `human-score.json`:
   ```bash
   python3 evals/judge_pairs.py --run <run> --human score
   ```

6. Check which skill loads when a request names none. You get `triggers.json`:
   ```bash
   python3 evals/run_triggers.py --model claude-sonnet-5-6 --run <run>
   ```

7. Save the compliance scores:
   ```bash
   python3 - <<'PY' > evidence/<run>/compliance.json
   import json, subprocess, sys
   from pathlib import Path
   run = Path("evidence/<run>")
   rows = []
   for name, info in sorted(json.loads((run / "run-meta.json").read_text())["outputs"].items()):
       if info["status"] == "error":
           continue
       case = f"evals/cases/{info['case']}.md"
       r = subprocess.run([sys.executable, "evals/score.py", case, str(run / name)], capture_output=True, text=True, check=True)
       rows.append({**json.loads(r.stdout), "arm": info["arm"], "repeat": info["repeat"]})
   print(json.dumps(rows, ensure_ascii=False, indent=2))
   PY
   ```

8. Write `evidence/<run>/README.md`. Use only numbers from the saved files, and state the limits.

## How judging works

The judge sees the brief, the answer key and two outputs named A and B. It does not see the arm, the skill rules or the compliance score. The `<!-- report -->` note after an output and any other HTML comment outside a code fence are removed first. The human sheet does the same.

The judge lists wrong claims and missing facts, then picks A, B or a tie. It sees each pair twice, with the order swapped. Two different winners count as a tie.

`thresholds.json` gives each skill one result: `keep`, `revise` or `reconsider`. `common` counts its rewrite pairs too, but `summary.json` also lists them apart.

## How compliance scoring works

`score.py` tells whether an output passes the mechanical rules. It does not tell whether the writing is better, and it does not affect the result of a skill.

A number is sourced if it appears in the case. It also counts when it equals one list size.

`score.py` also reports statistics on `TBD-n` marks: `tbd_ids`, `tbd_without_question`, `tbd_in_code`, `tbd_duplicate_questions`, and `tbd_without_inline`.

## Case layout

| Cases | Brief |
|---|---|
| `<type>-<lang>` (12) | A clean summary with subsections |
| `<type>-messy-<lang>` (15) | Unsorted notes with repeats, side topics and traps |
| `user-guide-branches-messy-<lang>` (3) | Longer messy support notes for one long task, with a branch, a step that cannot be undone and three problems |
| `tech-blog-incident-messy-<lang>`, `tech-blog-speedup-messy-<lang>` (6) | Longer messy notes with failed attempts, logs, a cost and an open question |
| `common-rewrite-<lang>` (3) | A wordy agent reply to rewrite |
| `user-guide-rewrite-<lang>` (3) | A finished guide, too technical for its readers, to rewrite |

Each file has these parts:

- Frontmatter: `lang` (`vi`, `en`, `ja`), `type` (`tech-blog`, `essay`, `user-guide`, `common`) and `non_tech` (`true` or `false`). Optional: `mode: rewrite` means that the brief is a finished text to rewrite: an agent reply for `common`, a document for the other types.
- A `# SIMULATED DATA` heading.
- `## Audience`: the reader.
- `## Brief`: all that the writer sees, together with `## Audience`.
- `## Facts`: the answer key for the judge. Every fact here must also be in `## Brief`. A `### Traps` part may list likely mistakes.

## Add a case from a real brief

1. Copy a matching case (`tech-blog-*.md`, `essay-*.md`, `user-guide-*.md`, or `common-*.md`).
2. Remove personal data and customer names.
3. Set `lang`, `type`, and `non_tech` in the frontmatter.
4. Fill `## Audience`, `## Brief`, and `## Facts` with exact numbers and names. Every fact under `## Facts` must also be in `## Brief`.
5. Update the top heading to mark the data as anonymized or simulated.

## If something goes wrong

| You see | What to do |
|---|---|
| `Error: --model needs a full model ID` | Use a full ID that starts with `claude-`, not a short name. |
| `Error: --run must stay inside ...` | Use a folder name inside `evidence/`, such as `v4`. |
| `Error: This run used <model>` | Pick a new `--run` name. One run holds one writer model. |
| `Error: The arm without skills lists: ...` | The harness found a plain-writing skill that the arm must not have. Do not use the outputs. Check for skills that Claude Code loads outside your user settings. |
| `skip: <file> (exists)` | Nothing. To write a file again, delete it first. If its pair was judged, also remove that pair from `judgments.json`, or the old result stays. |
| `error: <file> ...` | Read the message, then run the same command again. Saved files are skipped. |
| `Error: judgments.json compares ...` | One `judgments.json` holds one pair of arms. Move it away before you compare other arms. |
| `Error: ... It may hold your answers` | A filled sheet is never replaced. Move it away first if you want a new one. |
