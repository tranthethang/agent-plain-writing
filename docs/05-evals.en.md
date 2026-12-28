# Evals

`evals/` compares the skills with the same model without them. It is a small kit, not a benchmark.

| File | Role |
|---|---|
| `cases/` | 42 simulated cases in `vi`, `en` and `ja` (see "Case types") |
| `run_arms.py` | Writes each case in two arms, with and without the skills, through `claude -p` |
| `judge_pairs.py`, `judge-prompt.md` | Compares the two arms, pair by pair and blind. Applies the thresholds. Also makes and scores the human sheet |
| `thresholds.json` | The rules that turn wins, losses and ties into `keep`, `revise` or `reconsider` |
| `run_triggers.py`, `triggers.json` | Checks which skill loads when a request names none |
| `score.py` | Compliance check, not a quality score. Counts checker violations and numbers not found in the case. It also reports statistics on `TBD-n` marks |

## How it works

1. **Two arms, one harness.** Both arms use the same model, tools and brief. Each call runs in a new temp folder that hides your own skills and settings. The skill arm's prompt adds one line that names the skill.
2. **Blind judge.** An AI judge sees the brief, the answer key and two outputs, A and B, without knowing which arm wrote them. It lists wrong claims first, then picks a winner.
3. **Both orders.** The judge sees each pair twice, with A and B swapped. Two different winners count as a tie.
4. **Thresholds.** Commit `thresholds.json` before a full run. Do not change it after you see results.
5. **Human check.** You judge a small blind sample. When you agree with the judge on fewer than 70% of the pairs, treat the judge as not reliable.

Triggering is a separate eval, because the quality eval names the skill.

## Case types

| Cases | Brief |
|---|---|
| `<type>-<lang>` (12) | A clean summary with subsections |
| `<type>-messy-<lang>` (15) | Unsorted notes with repeats, side topics and traps |
| `user-guide-branches-messy-<lang>` (3) | Longer messy support notes for one long task, with a branch, a step that cannot be undone and three problems |
| `tech-blog-incident-messy-<lang>`, `tech-blog-speedup-messy-<lang>` (6) | Longer messy notes with failed attempts, logs, a cost and an open question |
| `common-rewrite-<lang>` (3) | A wordy agent reply to rewrite |
| `user-guide-rewrite-<lang>` (3) | A finished guide, too technical for its readers, to rewrite |

## Cost

**Every run calls a paid model.** Run `v3` has 18 cases, two arms and three repeats. Its recorded list price was $12.16, and 62 trigger calls reported no cost. Run `v4` has 6 cases and no trigger eval. It cost $3.71, plus $0.24 for the pilot. Run `v5` has 3 cases, three arms and three comparisons. It cost $6.05, plus $0.29 for the pilot. Run `v7` has 6 cases, three arms and three comparisons. It cost $11.50, plus $0.24 for the pilot. Run `v8` has the same size. It cost $10.02, plus $0.16 for the pilot. Add `--dry-run` to see the planned calls first. Try one case before a full run.

The steps are in [evals/README.md](../evals/README.md).

## Limits

- The judge is an AI. In run `v3`, no human checked its choices. In run `v4`, one human agreed with it on 6 of 10 pairs, so it counts as not reliable there. In run `v5`, one human agreed with it on 3 of 6 pairs, and in run `v7` on 8 of 12, so the human's answers decide in both. In run `v8`, one human agreed with it on 10 of 12, and a stop rule on the human's answers decides.
- The sample is small, and the cases use simulated data.
- `score.py` tells whether an output passes the mechanical rules. In runs `v3`, `v4`, `v5`, `v7` and `v8`, outputs that passed often lost to outputs that did not.
- Each run has its own summary in [evidence/](../evidence/README.md). Start with [evidence/v3/](../evidence/v3/README.md) for the five skills of version `1.0.0`. Then read [evidence/v4/](../evidence/v4/README.md) for `user-guide` at version `1.1.0`, and [evidence/v5/](../evidence/v5/README.md) for `api-design` at version `1.2.0`. Version `2.0.0` removed that skill. [evidence/v6/](../evidence/v6/README.md) checks only which skill loads at version `2.0.0`. [evidence/v7/](../evidence/v7/README.md) tests `tech-blog` at version `3.0.0`. [evidence/v8/](../evidence/v8/README.md) tests `user-guide` at version `3.1.0`.

Next: [06-limitations](06-limitations.en.md).
