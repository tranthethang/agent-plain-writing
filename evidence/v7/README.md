# Run `v7`: do rules from real posts help `tech-blog`?

This run compares three versions of the same model on two new stories: without a skill, with the old `tech-blog` skill (`2.0.0`), and with the new one (`3.0.0`). Version `3.0.0` rewrites the structure rules from 15 real engineering posts and removes the length limit. All data is simulated.

**Outcome: not "keep".** The new skill won more pairs than it lost, but its share of wins is below the limit. No rule changed after the results. The user decides what comes next.

## Who decided

The human decided. One person judged all 12 Vietnamese and English pairs before the AI judge ran. They agreed with the judge on 8 of 12 (67%). The rule asks for at least 70%, which is 9 of 12, so the human's answers count.

| New skill against no skill | Pairs | Wins | Losses | Ties | Result |
|---|---|---|---|---|---|
| Human (decides) | 12 | 7 | 4 | 1 | not "keep" |
| Judge | 18 | 10 | 4 | 4 | revise |

- "Keep" needs wins in at least 2/3 of the pairs that are not ties. The human gives 7 of 11 (64%). One more win in place of a loss would reach the limit.
- The judge gives 10 of 14 (71%), which reaches that limit. It is "revise" because the judge found more claim errors with the skill (2.5) than without it (0.5).
- **The outcome does not depend on who decides.** Neither side gives "keep".
- No threshold, rule or answer on the sheet changed after the results. Commit `3a6789a` holds the empty sheet. Commit `295089a` holds the answers, from before the first judge call.

## All three comparisons

Only the first row decides. The other two explain it. All counts come from the judge.

| Comparison | Wins | Losses | Ties | Claim errors | Missing facts |
|---|---|---|---|---|---|
| New skill against no skill | 10 | 4 | 4 | 2.5 against 0.5 | 0 against 0 |
| Old skill against no skill | 4 | 10 | 4 | 0.5 against 1 | 1 against 0 |
| New skill against old skill | 14 | 1 | 3 | 2 against 0.5 | 0 against 1 |

- A win means that the judge preferred the first version in both orders. Two different winners count as a tie. The orders differed in 11 of the 54 pairs.
- The new skill beats the old one in 14 of 18 pairs. The human did not judge the second and third comparison.

### Results by story and language

New skill against no skill. Each cell shows wins / losses / ties.

| Side | Incident | Speedup | `vi` | `en` | `ja` |
|---|---|---|---|---|---|
| Human | 4 / 2 / 0 | 3 / 2 / 1 | 3 / 2 / 1 | 4 / 2 / 0 | no human check |
| Judge | 6 / 2 / 1 | 4 / 2 / 3 | 2 / 1 / 3 | 4 / 1 / 1 | 4 / 2 / 0 |

### Human check

| Pair | Human | Judge |
|---|---|---|
| incident `vi.1` | with the skill | tie |
| incident `vi.2` | without | with the skill |
| incident `vi.3` | with the skill | with the skill |
| incident `en.1` | with the skill | with the skill |
| incident `en.2` | without | without |
| incident `en.3` | with the skill | with the skill |
| speedup `vi.1` | tie | tie |
| speedup `vi.2` | without | without |
| speedup `vi.3` | with the skill | tie |
| speedup `en.1` | with the skill | with the skill |
| speedup `en.2` | without | tie |
| speedup `en.3` | with the skill | with the skill |

## What changed in the outputs

| In 18 outputs each | No skill | Old skill | New skill |
|---|---|---|---|
| Gives the cause before the first section | 15 | 1 | 18 |
| Has a code or log block | 18 | 18 | 18 |
| Code or log blocks in total | 45 | 45 | 47 |
| Ends with, or has, a section of advice for the reader | 15 | 0 | 0 |
| Average length, `vi` (syllables) | 592 | 452 | 490 |
| Average length, `en` (words) | 496 | 410 | 435 |
| Average length, `ja` (characters) | 1,158 | 950 | 984 |

An agent counted the first and fourth row by reading the openings and headings. The other rows come from the files.

**Made-up logs or measurements:** none found in any version. The new skill added two code sketches, and both have a label. Outputs without a skill often add a sum that the brief does not give, such as 4,298 × 3 ms ≈ 13 seconds. Those sums are correct.

## Why the new skill wins and loses

**Wins.** In most pairs that the new skill wins, the judge names the early cause. It also names less repetition, and that the post without a skill keeps the marketing line.

**Losses.** These causes come from the judge's reasons. The sheet asks the human for no reasons.

- **No advice for the reader.** The post without a skill has a lesson or a list that readers can use on their own system. The judge names this in all four losses. The new rule allows a checklist when a post draws two or more lessons, but no output used it.
- **No sum that explains the cause.** The 13-second sum appears in 5 of the 18 posts without a skill and in none with one.
- **A stray note.** The incident `en.2` output starts with "The draft is nearly clean, so I'm fixing the two flagged phrases…". It reads like a leftover from the skill's check step. Both the human and the judge preferred the other version.

**Claim errors with the new skill.** The judge counted the stray note, a labelled code sketch, a regret that the brief does not give ("Đáng lẽ tôi phải xem biểu đồ này trước", "I should have looked at this chart first"), and an order between two attempts that the brief leaves open (two Japanese posts).

## Compliance

All 36 outputs with a skill pass the checker when it runs without `--source`. Of the 18 without a skill, 12 pass. With `--source` and the brief, 3 of the 36 fail (incident `en.1` and `ja.2`, speedup `ja.2`, all with the new skill). Each number it flags is in the brief, joined to its unit, such as `took=39s` or `total=1.9s`. The checker is the `3.0.0` one for all three versions, so the old skill is scored without its length limit and with the longer paragraph limit.

## Calls and cost

| Part | Calls | Failed or invalid | List price |
|---|---|---|---|
| Writing, without a skill | 18 | 0 | $0.88 |
| Writing, old skill | 18 | 0 | $2.60 |
| Writing, new skill | 18 | 0 | $2.62 |
| Judging, three comparisons | 108 | 0 | $5.41 |
| Total | 162 | 0 | $11.50 |

The pilot cost another $0.24. No pair was left out.

## Limits

- **Two simulated stories.** Each has three languages and three repeats. The 18 pairs are not 18 independent tests, and this is not statistical proof.
- **One human, 12 pairs.** The Japanese pairs have no human check.
- **The check was not fully blind.** The human knew the new rules and had one pilot output with the skill open before judging. The pilot used another story. The stray note could also give away one pair.
- **The agent that wrote the stories also wrote the rules.** The stories were committed first.
- **An unsteady judge.** The outputs without a skill are the same files in two comparisons, but got 0.5 claim errors in one and 1 in the other.
- **Two old-skill notes were not removed.** Two `2.0.0` outputs write their closing note in a form that the scripts do not strip, so the judge saw it. This affects only the second and third comparison.
- **One model family.** `claude-sonnet-5-6` writes and `claude-opus-5-6` judges. They may share tastes.
- **No native Japanese review** of the stories or the new sample.
- **Not comparable with `v3`.** The stories are different.

## Files

| File | Holds |
|---|---|
| `<case>.none.<n>.md` | Raw outputs without a skill, repeat `n` |
| `<case>.skills-v2.0.0.<n>.md`, `<case>.skills.<n>.md` | Raw outputs with the old and the new skill |
| `run-meta.json` | Model, versions, cost, time and loaded skills for each output |
| `judgments.json`, `summary.json` | New skill against no skill: every judge reply, then the counts |
| `old-vs-none/`, `new-vs-old/` | The other two comparisons, with copies of the same outputs |
| `human-sheet.md`, `human-key.json`, `human-score.json` | Blind sheet with the human's answers, its key, and its score |
| `compliance.json` | Checker results from `evals/score.py`. They do not affect the result |
| `pilot/` | The pilot run on the old full-disk story. It is not counted here |
