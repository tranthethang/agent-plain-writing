# Run `v5`: does a looser template help `api-design`?

This run compares three versions of the same model on a new story: without a skill, with the old `api-design` skill (`1.1.0`), and with the loosened one (`1.2.0`). Version `1.2.0` turns the fixed template into guidance and adds test cases. All data is simulated.

**Outcome: retire the `api-design` skill.** The stop rule, set before this run, retires it on any result other than "keep" against no skill. The result rests on one simulated story.

## Who decided

The human decided. One person judged all 6 Vietnamese and English pairs blind, before the AI judge ran. They agreed with the judge on 3 of 6 (50%). The rule asks for at least 70%, so the human's answers count.

| Loosened skill against no skill | Pairs | Wins | Losses | Ties | Result |
|---|---|---|---|---|---|
| Human (decides) | 6 | 1 | 5 | 0 | not "keep" |
| Judge | 9 | 4 | 3 | 2 | revise |

- "Keep" needs more wins than losses, and wins in at least 2/3 of the pairs that are not ties. The human gives 1 of 6. The judge gives 4 of 7.
- **The outcome does not depend on who decides.** Neither side gives "keep".
- The judge found 0 claim errors with the loosened skill and 2.5 without a skill. It found no missing fact in either.
- No threshold and no answer on the sheet changed after the results. Commit `e60fda7` holds the empty sheet. The answers were committed before the first judge call.

## All three comparisons

Only the first row decides. The other two explain it. All counts come from the judge.

| Comparison | Wins | Losses | Ties | Claim errors |
|---|---|---|---|---|
| Loosened skill against no skill | 4 | 3 | 2 | 0 against 2.5 |
| Old skill against no skill | 0 | 9 | 0 | 13 against 0 |
| Loosened skill against old skill | 9 | 0 | 0 | 0 against 11 |

- A win means that the judge preferred the first version in both orders. Two different winners count as a tie. The orders differed in 2 of the 27 pairs, both in the first comparison.
- The loosened skill beats the old one in every pair. The old skill loses every pair to no skill, as in `v3`.
- The human did not judge the second and third comparison.

### Results by language

Loosened skill against no skill. Each cell shows wins / losses / ties.

| Side | `vi` | `en` | `ja` |
|---|---|---|---|
| Human | 0 / 3 / 0 | 1 / 2 / 0 | no human check |
| Judge | 0 / 2 / 1 | 2 / 0 / 1 | 2 / 1 / 0 |

### Human check

| Pair | Human | Judge |
|---|---|---|
| `vi.1` | without | without |
| `vi.2` | without | without |
| `vi.3` | without | tie |
| `en.1` | without | with the skill |
| `en.2` | with the skill | with the skill |
| `en.3` | without | tie |

## What changed in the outputs

| In 9 outputs each | No skill | Old skill | Loosened skill |
|---|---|---|---|
| Has a test section | 7 | 0 | 9 |
| Has a JSON example | 5 | 9 | 0 |
| Types `parcel_id` as `string`, which the brief does not say | 0 | 6 | 0 |
| Uses `TBD-n` | 0 | 9 | 1 |
| Characters in total | 23,836 | 21,658 | 25,928 |

The three faults behind the losses in `v3` are gone: no tests, a guessed type, and many `TBD-n` marks. The model without a skill does most of this unaided.

## Why the loosened skill still loses

**The missing JSON example is the likely cause.** Version `1.2.0` calls an example "optional", and no output has one. The human preferred the output without the skill in all 5 pairs where that output has a JSON example. They preferred the skill in the one pair where neither has one (`en.2`). The sheet asks for no reasons, so this is a pattern in 6 pairs, not a proven cause.

The judge names the JSON example in both orders of both Vietnamese losses. It also names fewer open questions, for example about authentication and the error body.

> Judge, `vi.1`: Cả hai đều chính xác và đầy đủ, nhưng A giúp lập trình viên và QA triển khai nhanh hơn nhờ có JSON mẫu cho request và response, kịch bản kiểm thử đánh số với giá trị `changes_left` cụ thể, và danh sách điểm chưa quy định rộng hơn (xác thực, cấu trúc body lỗi, kiểu của `parcel_id`), dù B có nêu thêm trường hợp chọn lại đúng khung giờ hiện tại.

In this reply, A is the output without the skill.

**Where the skill helped.** In `en.1` and `ja.3`, the output without a skill returns `parcel_not_changeable` for every parcel that is not `scheduled`. The brief gives that error only for `out_for_delivery`. The skill outputs ask an open question instead.

## Next step

Retire the skill in a separate run, and move its word and voice rules to `common`. That run removes a skill folder, so it is a breaking change.

An example rule might change the result, but this run did not test it. The stop rule was set to avoid another round of changes to this skill.

## Compliance

All 18 outputs with a skill pass the checker. Of the 9 without a skill, 5 pass. The old skill passes 9 of 9 and loses 9 of 9, so passing does not show better writing.

## Calls and cost

| Part | Calls | Failed or invalid | List price |
|---|---|---|---|
| Writing, without a skill | 9 | 0 | $0.42 |
| Writing, old skill | 9 | 0 | $1.47 |
| Writing, loosened skill | 9 | 0 | $1.44 |
| Judging, three comparisons | 54 | 0 | $2.72 |
| Total | 81 | 0 | $6.05 |

The pilot cost another $0.29. No pair was left out.

## Limits

- **One simulated story.** It has three languages and three repeats. The 9 pairs are not 9 independent tests.
- **One human, 6 pairs.** They gave no reasons. The Japanese pairs have no human check.
- **An unsteady judge.** The outputs without a skill are the same files in two comparisons. The judge counted 2.5 claim errors in one and 0 in the other.
- **One model family.** `claude-sonnet-5-6` writes and `claude-opus-5-6` judges. They may share tastes.
- **No native Japanese review.** No native reader has checked the Japanese story or the new Japanese rules.
- **Not comparable with `v3`.** The story and the judge's note on open questions both changed.

## Files

| File | Holds |
|---|---|
| `<case>.none.<n>.md` | Raw outputs without a skill, repeat `n` |
| `<case>.skills-v1.1.0.<n>.md`, `<case>.skills.<n>.md` | Raw outputs with the old and the loosened skill |
| `run-meta.json` | Model, versions, cost, time and loaded skills for each output |
| `judgments.json`, `summary.json` | Loosened skill against no skill: every judge reply, then the counts |
| `old-vs-none/`, `new-vs-old/` | The other two comparisons, with copies of the same outputs |
| `human-sheet.md`, `human-key.json`, `human-score.json` | Blind sheet with the human's answers, its key, and its score |
| `compliance.json` | Checker results from `evals/score.py`. They do not affect the result |
| `pilot/` | The pilot run on the old booking story. It is not counted here |
