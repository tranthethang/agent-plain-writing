# Evals

`evals/` tests the skills with a real agent. It is a small kit, not a benchmark.

| File | Role |
|---|---|
| `cases/` | 18 cases: `tech-blog`, `essay`, `api-design`, `user-guide`, and `common`, each in `vi`, `en`, `ja`, plus 3 extra `api-design-speed` cases. All data is simulated |
| `smoke-prompts.md` | The Smoke set: 5 prompts for a quick check after a change |
| `generate_baseline.py` | Generates `without_skill` baseline outputs via Gemini HTTP API (default `gemini-4-helium`) and writes the matching manual prompt pack `evidence/<run>/prompts.md` |
| `score.py` | Compliance check, not a quality score. Counts numbers not found in the case, and for `api-design` also reports `tbd_ids`, `tbd_without_question`, `tbd_in_code`, `tbd_duplicate_questions`, and `tbd_without_inline` |
| `judge-prompt.md` | Prompt for an AI judge (clarity, coverage, and per-type semantic checks for `api-design`, `tech-blog`, `essay`, `user-guide`, and `common`) |

## Workflow

Evals use two branches that share one prompt template from `evals/generate_baseline.py`:

- **Baseline (`without_skill`):** `generate_baseline.py` calls the Gemini HTTP API (`GEMINI_API_KEY` from env or `evals/.env`) and writes `evidence/<run>/<case>.without_skill.md` plus `evidence/<run>/baseline-meta.json`.
- **Skill (`with_skill`):** run the generated prompts from `evidence/<run>/prompts.md` manually in Antigravity or Claude Code to produce `evidence/<run>/<case>.with_skill.md`.

Automated pairwise comparison between the two branches stays separate.

1. Local gate: `python3 -m unittest discover -s tests` and `python3 scripts/sync_shared.py --check`.
2. Install all five skills: `npx skills add tranthethang/agent-plain-writing -g`.
3. Generate the prompt pack (no API key needed): `python3 evals/generate_baseline.py --run <run> --prompts-only` (add `--all` for all 18 cases).
4. Optional: run the API baseline: `python3 evals/generate_baseline.py --run <run>` (supports `--dry-run`, `--force`, `--model`, `--temperature`).
5. Run the prompts from `evidence/<run>/prompts.md` in your IDE agent. Each prompt writes its output to `evidence/<run>/<case>.with_skill.md`.
6. Score each output and save the results in `evidence/<run>/results.json`:

```bash
python3 evals/score.py evals/cases/tech-blog-en.md evidence/<run>/tech-blog-en.with_skill.md
python3 evals/score.py evals/cases/tech-blog-en.md evidence/<run>/tech-blog-en.with_skill.md --judge-prompt
```

`evals/README.md` has a short script that scores every output of a run into one `results.json`.

## Honest limits

- Run outputs are saved in `evidence/` and tracked by git. Each run has its own summary in [evidence/](../evidence/README.md). A run has a compliance check only (does the output pass the mechanical rules), so it does not prove that the skill improves writing.
- The cases in `evals/cases/` cover every document type. Which cases a run covered is in that run's `README.md`.
- The judge is an AI. Its scores are not verified against human readers.
- Cases use simulated data. To add a case from a real brief, see `evals/README.md`.

Next: [06-limitations](06-limitations.en.md).
