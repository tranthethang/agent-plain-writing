# Run `v8`: do looser rules help `user-guide`?

This run compares three versions of the same model on two new stories: without a skill, with the old `user-guide` skill (`3.0.0`), and with the new one (`3.1.0`). Version `3.1.0` loosens the fixed template. All data is simulated.

**Outcome: remove the skill.** The human gave the new skill 4 wins, 7 losses and 1 tie against no skill. A rule set before the run says that more losses than wins means "remove the skill", whatever the judge says. No skill was removed in this run. The user decides what comes next.

## Who decided

One person judged all 12 Vietnamese and English pairs before the AI judge ran.

| New skill against no skill | Pairs | Wins | Losses | Ties | Result |
|---|---|---|---|---|---|
| Human (decides) | 12 | 4 | 7 | 1 | remove the skill |
| Judge | 18 | 8 | 10 | 0 | reconsider |

- **The outcome does not depend on who decides.** The judge also gives the skill more losses than wins. It agreed with the human on 10 of 12 pairs (83%), above the 70% limit.
- No threshold, rule or answer on the sheet changed after the results. Commit `9c59c21` holds the empty sheet. Commit `157a744` holds the answers, from before the first judge call.

## The two stories gave opposite results

New skill against no skill. Each cell shows wins / losses / ties.

| Side | Long task with branches | Technical guide to rewrite | `vi` | `en` | `ja` |
|---|---|---|---|---|---|
| Human | 0 / 6 / 0 | 4 / 1 / 1 | 2 / 3 / 1 | 2 / 4 / 0 | no human check |
| Judge | 0 / 9 / 0 | 8 / 1 / 0 | 3 / 3 / 0 | 3 / 3 / 0 | 2 / 4 / 0 |

The skill lost every pair on the long task, for both sides. It won most pairs on the rewrite. The rule counts both stories together.

## All three comparisons

Only the first row decides. The other two explain it. All counts come from the judge.

| Comparison | Wins | Losses | Ties | Claim errors | Missing facts |
|---|---|---|---|---|---|
| New skill against no skill | 8 | 10 | 0 | 0 against 2 | 6.5 against 4.5 |
| Old skill against no skill | 8 | 10 | 0 | 1 against 2 | 8.5 against 5.5 |
| New skill against old skill | 11 | 6 | 1 | 0 against 1 | 6.5 against 8.5 |

- A win means that the judge preferred the first version in both orders. Two different winners count as a tie. The orders differed in 1 of the 54 pairs.
- The new rules beat the old ones in 11 of 18 pairs, but have the same score as the old ones against no skill.
- The old skill also lost all 9 pairs on the long task and won 8 of 9 on the rewrite.

### Human check

| Pair | Human | Judge |
|---|---|---|
| branches `vi.1`, `vi.2`, `vi.3` | without, in all three | without, in all three |
| branches `en.1`, `en.2`, `en.3` | without, in all three | without, in all three |
| rewrite `vi.1` | with the skill | with the skill |
| rewrite `vi.2` | with the skill | with the skill |
| rewrite `vi.3` | tie | with the skill |
| rewrite `en.1` | without | with the skill |
| rewrite `en.2` | with the skill | with the skill |
| rewrite `en.3` | with the skill | with the skill |

## Why the new skill loses on the long task

The reasons come from the sheet and from the judge. The nine lost pairs have 18 judge replies.

- **One long list instead of two parts.** Without a skill, all 9 outputs split the steps into the old phone and the new phone. The new rule asks for one unbroken list, and 7 of 9 outputs follow it with 13 or 14 steps. The human names the clean split in all six losses. This points at rule 1, the main change in `3.1.0`.
- **An internal note in the text.** Seven of the 9 outputs show a line such as "TBD-1: What should an owner do to move the watch if the old phone is lost or broken?". The outputs without a skill usually say in plain words that the guide does not cover this case. The line comes from a rule in `shared/families/plain.md`: "In a guide, write `TBD-n <specific question>` or ask." This run did not change that rule. The human names the `TBD-1` line in four of the six losses, and the judge in 14 of 18 replies.
- **The warning.** Both sides like one clear warning before the first step, which the outputs without a skill have. The new rule puts the warning inside the step.

The pairs `en.2` and `vi.1` show no `TBD-1` line in the text, and still lost. So that line does not explain every loss.

## Why the new skill wins on the rewrite

- **No internal mechanism.** All 9 outputs without a skill keep terms such as TLS or WebP. No output with a skill does. Both sides name this in most wins.
- **Right button names.** Two outputs without a skill tell the reader to tap **Confirm**, but the button is **Pair**.

The human preferred no skill once (`en.1`), for its heading on when photos appear and its bold warning about duplicates.

## What changed in the outputs

| In 18 outputs each | No skill | Old skill | New skill |
|---|---|---|---|
| Long task split into parts (of 9) | 9 | 9 | 2 |
| Has a paragraph between two steps of one list or part | 0 | 14 | 0 |
| Gives the cause for each problem that has one | 18 | 18 | 18 |
| Has a troubleshooting table | 0 | 18 | 0 |
| Shows a `TBD-1` line | 0 | 8 | 7 |
| Average length, `vi` (syllables) | 342 | 206 | 319 |
| Average length, `en` (words) | 313 | 175 | 281 |
| Average length, `ja` (characters) | 825 | 480 | 781 |

A script counted these rows. An agent read three outputs again where the script found no cause.

## Compliance

17 of the 18 outputs with the new skill pass the checker, and all 18 with the old skill do. Of the 18 without a skill, 9 pass. The failed one (branches `en.3`) has two sentences of 19 words, and the hard limit is 18. The checker is the `3.1.0` one for all three versions, so the old skill is scored without its step limit and its table check.

## Calls and cost

| Part | Calls | Failed or invalid | List price |
|---|---|---|---|
| Writing, without a skill | 18 | 0 | $0.83 |
| Writing, old skill | 18 | 0 | $2.35 |
| Writing, new skill | 18 | 0 | $2.40 |
| Judging, three comparisons | 108 | 0 | $4.45 |
| Total | 162 | 0 | $10.02 |

The pilot cost another $0.16. No pair was left out.

## Limits

- **Two simulated stories.** Each has three languages and three repeats. The 18 pairs are not 18 independent tests, and this is not statistical proof.
- **Several rules changed at once.** The result covers the whole package. It does not measure a single rule, so the causes above are readings of the reasons, not tests.
- **One human, 12 pairs.** The Japanese pairs have no human check.
- **The check was not fully blind.** The human knew the new rules. One unbroken list, or a `TBD-1` line, can show which version used the skill.
- **A quick check.** The answers were committed about 5 minutes after the empty sheet, which has about 17,500 words. The person confirms that they read the pairs and chose the answers.
- **One script changed after the outputs were written.** The first sheet showed a hidden comment that could name the version. `evals/judge_pairs.py` now removes hidden comments (commit `52d5425`). Nobody had judged a pair before that, and the output files did not change.
- **The agent that wrote the stories also wrote the rules.** The stories were committed first.
- **One model family.** `claude-sonnet-5-6` writes and `claude-opus-5-6` judges. They may share tastes.
- **No native Japanese review** of the stories or the new sample.
- **Not comparable with `v3` and `v4`.** The stories are different.

## Files

| File | Holds |
|---|---|
| `<case>.none.<n>.md` | Raw outputs without a skill, repeat `n` |
| `<case>.skills-v3.0.0.<n>.md`, `<case>.skills.<n>.md` | Raw outputs with the old and the new skill |
| `run-meta.json` | Model, versions, cost, time and loaded skills for each output |
| `judgments.json`, `summary.json` | New skill against no skill: every judge reply, then the counts |
| `old-vs-none/`, `new-vs-old/` | The other two comparisons, with copies of the same outputs |
| `human-sheet.md`, `human-key.json`, `human-score.json` | Blind sheet with the human's answers, its key, and its score |
| `compliance.json` | Checker results from `evals/score.py`. They do not affect the result |
| `pilot/` | The pilot run on the old feeding-schedule story. It is not counted here |
