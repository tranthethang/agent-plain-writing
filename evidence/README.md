# Evidence

Outputs and results from real-agent eval runs of the `agent-plain-writing` skills. Read a run's own `README.md` when it has one. Numbers from different runs are **not comparable** unless a run says so: the skills and the checker can change between runs.

## Folder layout

```
evidence/<run>/
├── README.md                          # summary of the run: results, excerpts, limits
├── <case>.none.<n>.md                 # raw output without the skills, repeat n
├── <case>.skills.<n>.md               # raw output with the skills, repeat n
├── run-meta.json                      # model, versions, cost and loaded skills for each output
├── judgments.json                     # every reply of the blind judge
├── summary.json                       # wins, losses, ties and the result for each skill
├── triggers.json                      # which skill loaded for each unnamed request
├── human-sheet.md                     # blind sheet for a human
├── human-key.json                     # which arm is A and B on the sheet
├── human-score.json                   # agreement between the human and the judge
└── compliance.json                    # mechanical scores from evals/score.py
```

Follow `evals/README.md` to make these files. Then write the run's `README.md`: use only numbers from the saved files, and state the limits. `v2/` is older and uses `<case>.with_skill.md`, `<case>.without_skill.md` and `results.json`.

## Runs

### `v8/`

Two new `user-guide` stories in three languages, three arms and three repeats, run on 2026-12-28. The arms are no skill, version `3.0.0` and version `3.1.0`. The models are the same as in `v3`. See [v8/README.md](v8/README.md).

| Version `3.1.0` against no skill | Wins / losses / ties |
|---|---|
| Human, 12 pairs (decides) | 4 / 7 / 1: remove the skill |
| Judge, 18 pairs | 8 / 10 / 0: reconsider |

A rule set before the run says that more losses than wins from the human means "remove the skill". The two stories differ: the skill lost all pairs on a long task with branches, and won most pairs on a technical guide to rewrite. No skill was removed in this run.

Limits: two simulated stories, one human with no Japanese pairs, a check that was not fully blind, and a writer and a judge from one model family.

### `v7/`

Two new messy `tech-blog` stories in three languages, three arms and three repeats, run on 2026-12-27. The arms are no skill, version `2.0.0` and version `3.0.0`. The models are the same as in `v3`. See [v7/README.md](v7/README.md).

| Version `3.0.0` against no skill | Wins / losses / ties |
|---|---|
| Human, 12 pairs (decides) | 7 / 4 / 1: not "keep" |
| Judge, 18 pairs | 10 / 4 / 4: revise |

The human and the judge agreed on 8 of 12 pairs, so the human's answers decide. "Keep" needs wins in at least 2/3 of the pairs that are not ties, and the human gives 7 of 11. Version `3.0.0` beat version `2.0.0` in 14 of 18 pairs, by the judge.

Limits: two simulated stories, one human with no Japanese pairs, a check that was not fully blind, and a writer and a judge from one model family.

### `v6/`

A trigger eval only: 31 requests that name no skill, three times each, run on 2026-12-27 with version `2.0.0`. The model is `claude-sonnet-5-6`. See [v6/README.md](v6/README.md).

| Expected | Hits |
|---|---|
| No skill, API spec requests | 12 of 12 |
| No skill, other requests | 30 of 30 |
| `common` | 14 of 15 |
| `user-guide` | 11 of 12 |
| `essay`, `tech-blog` | 24 of 24 |

Limits: a small set of simulated requests and one model. This run does not measure writing quality.

### `v5/`

One new messy `api-design` story in three languages, three arms and three repeats, run on 2026-12-26. The arms are no skill, version `1.1.0` and version `1.2.0`. The models are the same as in `v3`. See [v5/README.md](v5/README.md).

| Version `1.2.0` against no skill | Wins / losses / ties |
|---|---|
| Human, 6 pairs (decides) | 1 / 5 / 0 |
| Judge, 9 pairs | 4 / 3 / 2: revise |

Outcome: retire the skill. Version `2.0.0` removed it. The human and the judge agreed on 3 of 6 pairs, so the human's answers decide. Neither side gives "keep". Version `1.2.0` beat version `1.1.0` in all 9 pairs, by the judge.

Limits: one simulated story, one human with no Japanese pairs, and a writer and a judge from one model family.

### `v4/`

6 messy `user-guide` cases (one old story and one new), two arms and three repeats, written on 2026-12-24 and judged on 2026-12-25 with version `1.1.0`. The models are the same as in `v3`. See [v4/README.md](v4/README.md).

| Story | Wins / losses / ties |
|---|---|
| New: feeding schedule | 0 / 2 / 7 |
| Old: guest door code | 0 / 4 / 5 |
| Both | 0 / 6 / 12: revise |

One human agreed with the judge on 6 of 10 sampled pairs. That is below the 70% limit, so the judge is not reliable in this run. The human gave the skill 1 win, 8 losses and 1 tie.

Limits: a human check by one person on 10 pairs, two simulated stories, and a writer and a judge from one model family. The old skill never ran on the new story.

### `v3/`

18 messy and rewrite cases, two arms and three repeats, run on 2026-12-23 with version `1.0.0`. The writer is `claude-sonnet-5-6` and the judge is `claude-opus-5-6`. See [v3/README.md](v3/README.md).

| Skill | Wins / losses / ties | Result |
|---|---|---|
| `essay` | 7 / 0 / 2 | keep |
| `common` | 9 / 4 / 5 | keep, but only reply rewrites have more wins than losses |
| `api-design` | 0 / 9 / 0 | reconsider |
| `tech-blog` | 0 / 8 / 1 | reconsider |
| `user-guide` | 0 / 9 / 0 | reconsider |

Limits: one AI judge with no human check, one or two simulated stories for each skill, and a writer and a judge from one model family.

### `v3-essay-rejudge/`

The `essay` pairs of `v3`, judged again without an answer-key line that favored the skill. The result is 6 wins, 0 losses and 3 ties: still "keep". See [v3-essay-rejudge/README.md](v3-essay-rejudge/README.md).

### `v2/`

18 simulated cases, run on 2026-12-23 before version `1.0.0`. This run has no `README.md` of its own.

| Branch | Model and harness | Outputs with 0 violations |
|---|---|---|
| `with_skill` | `Gemini Helium (Medium)`, `antigravity`, one subagent per case | 18 of 18 |
| `without_skill` | `gemini-3.8-flash`, Gemini HTTP API | 8 of 18 |

The counts come from a new `evals/score.py` run on 2026-12-23 with the `1.0.0` checker. The `with_skill` outputs also have 0 warnings, 0 `invented_numbers` and 0 `TBD-n` issues. `results.json` keeps the scores of the original run.

Limits: the branches used different models and harnesses, so the difference cannot be credited to the skill. A checker score shows compliance with its rules, not better writing.
