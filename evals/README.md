# Run the evals

This guide shows you how to run the checks for `agent-plain-writing` skills. All cases under `cases/` use simulated data. No real customer names or metrics are included.

## Before you start

- Both tests exit `0`: `python3 -m unittest discover -s tests` and `python3 scripts/sync_shared.py --check`.
- All five skills are installed: `npx skills add tranthethang/agent-plain-writing -g`.
- You picked a run folder name, such as `20261124-101500`.

## Run an eval

Each run has two branches that share one template from `evals/generate_baseline.py`. The baseline branch (`without_skill`) saves files from Gemini. The skill branch (`with_skill`) uses Antigravity or Claude Code.

Pairwise comparison between the two branches stays separate.

1. Create the shared prompts without an API key:
   ```bash
   python3 evals/generate_baseline.py --run <run> --prompts-only
   ```
   You get `evidence/<run>/prompts.md` with 5 smoke cases (`common-vi`, `api-design-en`, `tech-blog-ja`, `essay-vi`, `user-guide-ja`). Add `--all` for all 18 cases.

2. Optional: preview the baseline run with no network call:
   ```bash
   python3 evals/generate_baseline.py --run <run> --dry-run
   ```

3. Optional: generate the baseline files (`without_skill`):
   ```bash
   python3 evals/generate_baseline.py --run <run>
   ```
   The script reads `GEMINI_API_KEY`, `GEMINI_API_MODEL`, and `GEMINI_API_URL` from your shell or `evals/.env`. It defaults to `gemini-4-helium` and accepts `--model` and `--temperature`. It skips saved files unless you pass `--force`, writing `evidence/<run>/<case>.without_skill.md` and `evidence/<run>/baseline-meta.json`.

4. Run each block from `evidence/<run>/prompts.md` in a fresh chat. Use Antigravity or Claude Code. Save each output to `evidence/<run>/<case>.with_skill.md`.

5. Score one output file:
   ```bash
   python3 evals/score.py evals/cases/tech-blog-en.md evidence/<run>/tech-blog-en.with_skill.md
   ```

6. Save all scores into `evidence/<run>/results.json`:
   ```bash
   python3 - <<'PY' > evidence/<run>/results.json
   import json, subprocess, sys
   from pathlib import Path
   run = Path("evidence/<run>")
   rows = []
   for out in sorted(run.glob("*.with_skill.md")):
       case = Path("evals/cases") / (out.name.replace(".with_skill.md", "") + ".md")
       r = subprocess.run([sys.executable, "evals/score.py", str(case), str(out)], capture_output=True, text=True, check=True)
       rows.append(json.loads(r.stdout))
   print(json.dumps(rows, ensure_ascii=False, indent=2))
   PY
   ```

7. Print the AI judge instructions for one output:
   ```bash
   python3 evals/score.py evals/cases/tech-blog-en.md evidence/<run>/tech-blog-en.with_skill.md --judge-prompt
   ```

## How scoring works

The score is a compliance check: it tells whether an output passes the mechanical rules. It does not tell whether the writing is better.

`score.py` drops text after the last `<!-- report -->` line outside code fences. A `---` line cuts nothing.

A number is sourced if it appears in the case. It also counts when it equals one list size.

For `api-design`, `score.py` also reports `tbd_ids`, `tbd_without_question`, `tbd_in_code`, `tbd_duplicate_questions`, and `tbd_without_inline`.

The judge adds semantic keys by type:

- `api-design`: `invented_gaps`, `lost_rules`, `repeated_facts`, `misframed_tbd`, and `template_violations`.
- `tech-blog`: `narrator_shift`, `lost_causal_link`, and `mismatched_comparison`.
- `essay`: `explained_ending`, `flat_restatement`, and `no_inner_voice`.

## Case layout

Each file in `cases/` (`<type>-<lang>.md`) has five parts:

- Frontmatter: `lang` (`vi`, `en`, `ja`) and `type` (`tech-blog`, `essay`, `api-design`, `user-guide`, `common`). Also set `non_tech` (`true` or `false`). Optional `short_brief: true` checks length against `length_short` in `profile.json` and reports `short_brief`.
- A `# SIMULATED DATA` heading.
- `## Audience` describing the reader.
- `## Brief` with subsections by type:
  - `tech-blog` and `essay`: `### Summary`, `### Main points`, `### Reader`, `### Voice`, `### Sample paragraph`, `### Words to use or avoid`.
  - `api-design`: `### Idea`, `### Business rules`, `### Glossary` (no `### Template`).
  - `user-guide`: `### Feature`, `### Steps` (with exact button labels), `### Reader`, `### Common errors`.
  - `common`: `### Summary`, `### Reader`, `### Words to use or avoid`.
- `## Facts` listing every number and proper name from the brief.

## Add a case from a real brief

1. Copy a matching case (`tech-blog-*.md`, `essay-*.md`, `api-design-*.md`, `user-guide-*.md`, or `common-*.md`).
2. Remove personal data and customer names.
3. Set `lang`, `type`, and `non_tech` in the frontmatter.
4. Fill `## Audience`, `## Brief`, and `## Facts` with exact numbers and names.
5. Update the top heading to mark the data as anonymized or simulated.

## If something goes wrong

| You see | What to do |
|---|---|
| `Error: Missing GEMINI_API_KEY` | Add `GEMINI_API_KEY` to your shell or `evals/.env`, or pass `--prompts-only`. |
| `Error: Invalid --run name` or `--run must stay inside` | Use a plain folder name like `20261124-101500` inside `evidence/`. |
| `skip: <case> (exists: ...)` | Pass `--force` to overwrite the existing `.without_skill.md` file. |
| `Gemini API HTTP 429` or `5xx` error | Wait and re-run the same command. Saved files are skipped. |
| `empty text output` or `non-STOP finishReason` | Check the printed error, then re-run that case. |
