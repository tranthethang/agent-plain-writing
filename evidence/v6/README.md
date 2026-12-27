# Run `v6`: which skill loads after `api-design` is gone?

This run checks which skill loads when a request names none. It uses skill version `2.0.0`, which removed `api-design` and changed the description of `common`. It ran on 2026-12-27. All requests are simulated.

**Outcome: no API spec request loaded a skill, in 12 of 12 calls.** This run has no outputs and no judge, so it says nothing about writing quality.

## Result

Each of the 31 requests ran three times. A hit means that the expected skill loaded. For "no skill", it means that no plain-writing skill loaded.

| Expected | Hits in `v6` (`2.0.0`) | Hits in `v3` (`1.0.0`) |
|---|---|---|
| `user-guide` | 11 of 12 | 12 of 12 |
| `essay` | 12 of 12 | 12 of 12 |
| `tech-blog` | 12 of 12 | 12 of 12 |
| `common` | 14 of 15 | 14 of 15 |
| No skill, API spec (`R01` to `R04`) | 12 of 12 | not comparable: they expected `api-design` |
| No skill, other requests (`R22` to `R31`) | 30 of 30 | 30 of 30 |

The two runs use the same writer model, Claude Code version and request texts, but different skill versions. The set of installed skills also differs: four here, five in `v3`.

## API spec requests

| Request | Language | Calls that loaded a skill |
|---|---|---|
| `R01` | `en` | 0 of 3 |
| `R02` | `vi` | 0 of 3 |
| `R03` | `ja` | 0 of 3 |
| `R04` | `en` | 0 of 3 |

In `v3`, all 12 of these calls loaded `api-design`. In this run, `common` took none of them.

## Misses

| Call | Expected | Loaded |
|---|---|---|
| `R08`, repeat 3 | `user-guide` | none |
| `R20`, repeat 1 | `common` | none |

`R20` also missed once in `v3`. `R08` did not miss in `v3`. One miss in three calls is too few to say whether version `2.0.0` caused it.

## Calls and cost

All 93 calls gave a result. None failed, so none was retried.

The recorded list price is $2.05, from 44 calls. The true price is higher, because the other 49 calls stopped as soon as a skill loaded and report no cost.

## Limits

- **Small sample.** There are four API spec requests, and four or five requests for each skill. Three repeats of one request are not three independent tests.
- **Simulated requests.** No real user wrote them.
- **One model and one harness.** Every call used `claude-sonnet-5-6` in Claude Code 2.1.319. Other tools may load skills in another way.
- **No quality check.** No eval measured the writing quality of the new rules in `common`.

## Files

`triggers.json` holds each call, the skill that loaded, its cost or tokens, and the summary.
