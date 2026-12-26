# Run `v4`: does continuous step numbering help `user-guide`?

This run compares the same model with and without the `user-guide` skill, version `1.1.0`. That version continues the step numbers when it splits a long procedure. All cases use simulated data.

**The judge is not reliable in this run.** One human judged 10 of the 18 pairs and agreed with the judge on 6 (60%). `thresholds.json` asks for at least 70%. The human was harder on the skill than the judge was. See "Human check".

## Result

The judge's counts give **revise**: 0 wins, 6 losses and 12 ties. In `thresholds.json`, ties in more than half of the pairs give "revise". Treat this result with care, because the human saw fewer ties and more losses.

| Story | Wins | Losses | Ties |
|---|---|---|---|
| New: feeding schedule (`user-guide-feeder-messy`) | 0 | 2 | 7 |
| Old: guest door code (`user-guide-messy`) | 0 | 4 | 5 |
| Both | 0 | 6 | 12 |

- A win means that the judge preferred the output with the skill in both orders. Two different winners count as a tie. The orders differed in 7 of 18 pairs.
- The judge found no wrong claim and no missing fact in either arm.
- The two stories agree: no wins, some losses, and mostly ties. The old story shaped the fix, so the new story carries more weight.
- No threshold changed after the results.

### Results by language

Each cell shows wins / losses / ties over three repeats.

| Story | `vi` | `en` | `ja` |
|---|---|---|---|
| New | 0 / 1 / 2 | 0 / 1 / 2 | 0 / 0 / 3 |
| Old | 0 / 1 / 2 | 0 / 2 / 1 | 0 / 1 / 2 |

### Step numbers

All 18 skill outputs split the procedure under two or three headings. **None of them restarts at 1.** In `v3`, all 9 skill outputs restarted.

### Human check

The sheet has 10 pairs in Vietnamese and English. This table shows both opinions on those same pairs.

| On the 10 sampled pairs | Wins | Losses | Ties |
|---|---|---|---|
| Human | 1 | 8 | 1 |
| Judge | 0 | 5 | 5 |

- The human agreed with all 5 losses that the judge gave.
- The 4 disagreements are all pairs that the judge called a tie. The human picked the output without the skill in 3 of them, and the output with the skill in 1 (`user-guide-feeder-messy-vi.3`).
- By story, the human gave 1 win, 4 losses and 1 tie on the new one, and 0 wins and 4 losses on the old one.
- **The human reports a blind check.** The answers arrived after the judge had run and after a summary of its results was sent. The human says that they chose all 10 answers before they read that summary. The saved files cannot confirm this.

### Compared with `v3`

On the old story, `v3` had 0 wins, 9 losses and 0 ties with version `1.0.0`. This run has 0 wins, 4 losses and 5 ties on the same story. That fits the idea that the restart caused some losses, but does not prove it: both arms were written again, and the judge ran in a newer Claude Code version (2.1.352, not 2.1.319). The human check also weakens it: the human gave the skill 4 losses in the 4 old-story pairs on the sheet, and the judge called one of them a tie.

The old skill never ran on the new story. That story cannot show what the new rule changed.

## Why the skill still loses

The judge gives one reason for each order. This table counts the lost pairs where at least one reason names the point.

| Point in favor of the output without the skill | New story, 2 losses | Old story, 4 losses |
|---|---|---|
| Troubleshooting explains the cause or the fix better | 2 | 3 |
| A warning interrupts the numbered steps of the skill output | 1 | 3 |
| All steps stay in one unbroken list | 0 | 4 |

**Troubleshooting**, `user-guide-feeder-messy-en.1`. The output without the skill names the cause.

> Without: The clock is the most likely cause. Open your feeder's screen in the app and tap **Set clock**.

> With: | Food drops at the wrong time | Open your feeder screen and tap **Set clock**. |

> Judge: B explains the clock problem more clearly by putting the warning before the steps, giving the middle-of-the-night example and naming the clock as the likely cause of wrong meal times, while A interrupts its numbered steps with the warning.

In this reply, A is the output with the skill.

**Split list**, `user-guide-messy-en.2`. Continuous numbers did not remove this complaint.

> Judge: A gives one unbroken list of ten steps with the Sync warning right after the Sync step and clear fixes for the most common problem, while B splits the steps across two headings and interrupts them with a warning before Save.

In this reply, B is the output with the skill.

**What helped.** In `user-guide-feeder-messy-ja.2` and `user-guide-feeder-messy-vi.2`, one order preferred the skill output for its single run of numbers from 1 to 10. In `user-guide-messy-en.1`, one order preferred its table of problems and fixes. All three pairs are ties.

## Recommended next change

Change the troubleshooting rule: when the brief gives a likely cause, each table row states it before the fix. This is the only point that the judge names in both losses of the new story, and it also appears in 3 of 4 losses of the old one.

The human agreed with the judge on both of those losses. The reasons still come only from the judge, because the sheet does not ask for any.

This is a hypothesis. Test it alone, on a story that did not shape it.

Do not remove the split rule on this evidence. The judge counts the split list against the skill only on the old story. On the new story, 8 of 9 outputs without the skill also split the procedure, and all 8 restart at 1.

## Compliance

All 18 outputs with the skill pass the checker, and none of the 18 without it does. As in `v3`, passing the checker did not go with winning.

## Calls and cost

| Part | Calls | Failed or invalid | List price |
|---|---|---|---|
| Writing, without the skill | 18 | 0 | $0.55 |
| Writing, with the skill | 18 | 0 | $2.14 |
| Judging | 36 | 0 | $1.02 |
| Total | 72 | 0 | $3.71 |

The pilot cost another $0.24. No pair was left out. There was no trigger eval, because the skill description did not change.

## Limits

- **Small sample.** There are two stories in three languages, with three repeats. The 18 pairs are not 18 independent tests.
- **Simulated stories.** We wrote them to look like real notes. No real user wrote them.
- **One model family.** `claude-sonnet-5-6` writes and `claude-opus-5-6` judges. They may share tastes.
- **Weak human check.** One person judged 10 pairs, none in Japanese. Only their own word shows that they had not seen the results. See "Human check".
- **No native Japanese review.** No native reader has checked the new Japanese story.
- **No old skill on the new story.** See "Compared with `v3`".

## Files

| File | Holds |
|---|---|
| `<case>.none.<n>.md`, `<case>.skills.<n>.md` | Raw outputs without and with the skill, repeat `n` |
| `run-meta.json` | Model, versions, cost, time and loaded skills for each output |
| `judgments.json`, `summary.json` | Every judge reply, then the counts and the result |
| `compliance.json` | Checker results from `evals/score.py`. They do not affect the result |
| `human-sheet.md`, `human-key.json`, `human-score.json` | Blind sheet with the human's answers, its key, and its score |
| `pilot/` | The pilot run. Its pair is not counted here |
