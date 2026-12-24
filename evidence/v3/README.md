# Run `v3`: do the skills improve writing?

This run compares the same model with and without the five skills, on the same briefs and the same harness. It measures skill version `1.0.0`. All cases use simulated data.

**No human check exists.** Nobody filled in the blind sheet, so the user's agreement rate with the judge is unknown (`human-score.json`: 0 of 10 items compared). Read every result below as the opinion of one AI judge.

## Result

| Skill | Wins | Losses | Ties | Claim errors, without / with | Trigger hits | Writing cost, without / with | Result |
|---|---|---|---|---|---|---|---|
| `essay` | 7 | 0 | 2 | 1 / 0 | 12 of 12 | $0.27 / $1.09 | **keep** |
| `common` | 9 | 4 | 5 | 0 / 0 | 14 of 15 | $0.49 / $1.72 | **keep** |
| `api-design` | 0 | 9 | 0 | 0 / 5.5 | 12 of 12 | $0.39 / $1.28 | **reconsider** |
| `tech-blog` | 0 | 8 | 1 | 0 / 0 | 12 of 12 | $0.30 / $1.19 | **reconsider** |
| `user-guide` | 0 | 9 | 0 | 0 / 0 | 12 of 12 | $0.27 / $1.09 | **reconsider** |

- A win means that the judge preferred the output with the skill in both orders. Two different winners count as a tie. This happened in 7 of 54 pairs.
- Claim errors are the mean of the two orders, summed over the pairs. No output in either arm missed a fact from the answer key.
- The results follow `evals/thresholds.json`, which was committed before the full run. No threshold changed afterward.
- Costs are list prices from Claude Code.

### `common` depends on reply rewrites

| Case type | Wins | Losses | Ties |
|---|---|---|---|
| Reply rewrite (`common-rewrite`) | 6 | 0 | 3 |
| Status update (`common-messy`) | 3 | 4 | 2 |

The thresholds count both types together, so `common` gets "keep". The status updates alone have more losses than wins. The evidence supports the rewrite mode, not the skill as a whole.

### Results by language

Each cell shows wins / losses / ties over three repeats.

| Case type | `vi` | `en` | `ja` |
|---|---|---|---|
| `essay` | 3 / 0 / 0 | 2 / 0 / 1 | 2 / 0 / 1 |
| `common-rewrite` | 3 / 0 / 0 | 3 / 0 / 0 | 0 / 0 / 3 |
| `common-messy` | 2 / 0 / 1 | 1 / 2 / 0 | 0 / 2 / 1 |
| `api-design` | 0 / 3 / 0 | 0 / 3 / 0 | 0 / 3 / 0 |
| `tech-blog` | 0 / 2 / 1 | 0 / 3 / 0 | 0 / 3 / 0 |
| `user-guide` | 0 / 3 / 0 | 0 / 3 / 0 | 0 / 3 / 0 |

### Triggering

The right skill loaded for 62 of the 63 requests that need one. The one miss was a `common` request that loaded no skill. None of the 30 requests that need no skill loaded one.

### Compliance is not quality

All 54 outputs with the skills pass the checker. Without the skills, 32 of 54 pass. No `api-design` or `user-guide` output without the skill passes, yet the judge preferred all 18 of them. For these two types, passing the checker did not go with better writing.

## Excerpts

### `essay`

**Win**, `essay-messy-en.1`. The judge preferred an ending with no stated lesson.

> Without: If there is a lesson in it for me, it is somewhere in that arrangement: he helped, and he still had me do a part of the job with my own hands.

> With: I can still see the handle of that spoon going under the tire, and his hand setting it straight afterward.

**Tie**, `essay-messy-en.3`. The two orders gave different winners. One of them called these lines from the skill output awkward. This skill has no loss.

> With: The afternoon I was 12, I took a shortcut past the market and ran over a nail.

> With: He held on, I counted, and neither the wheel nor the old man seemed to be in any hurry.

### `common`

**Win**, `common-rewrite-vi.2`. The output without the skill opens by talking about the rewrite.

> Without: Lập trình viên cần biết vì sao test lỗi, nên bản viết lại đi thẳng vào nguyên nhân, cách sửa và phần còn phải kiểm tra.

> With: Có vẻ `test_login_timeout` lỗi vì fixture của test đặt timeout 1 giây.

**Loss**, `common-messy-en.3`. The skill output has no headings and leaves the action for support staff to its last line. The other output puts it under "What to do", right after the summary.

> With (last line): If a user still has no reset email, ask them to request a new one.

### `api-design`

**Loss**, `api-design-messy-en.1`. The output without the skill has a guest and staff table and ten test cases. The skill output has neither, and it states a type that the brief does not give.

> Without: | 5 | Staff, less than 24 hours before check-in | `200`, status `cancelled`, refund job queued |

> With: | `booking_id` | Request | string | Yes | Path parameter |

**Loss**, `api-design-messy-ja.1`. The skill output also states a response body that the brief does not give.

> With: {"status": "cancelled"}

### `tech-blog`

**Loss**, `tech-blog-messy-en.1`. The output without the skill gives the cause in its opening. It also has a code sketch, labelled as not production code, and a checklist.

> Without: The cause was a 200 GB disk that had filled up completely with temp files our resize worker never deleted.

> With: We had no disk alert at all, so nothing on our side told us that the disk was filling up.

**Tie**, `tech-blog-messy-vi.2`. In one order, the judge preferred the skill output for its clear chain of causes.

> With: Gặp ảnh hỏng, bước resize báo lỗi và worker không đi tới lệnh xóa.

### `user-guide`

**Loss**, `user-guide-messy-en.1`. The output without the skill is one list of 10 steps. The skill splits it into two lists that both start at 1.

> Without: 10. While near the door, tap **Sync**.

> With: ## Create the code and send it to the lock

**Loss**, `user-guide-messy-vi.2`. The warning refers to a step number and splits the second list.

> With: **Chú ý:** Bắt buộc làm bước 6, nếu không khóa sẽ không bao giờ nhận được mã.

## Rules that may cause the losses

These are hypotheses from the judge's reasons and the rule text. This run did not test them. To test one, change the rule and run both arms again.

| Skill | Rule | What we saw |
|---|---|---|
| `user-guide` | At most 7 steps in a procedure, then split it (`steps_max`) | All 9 skill outputs have two lists that restart at 1. The judge names this in all 9 losses |
| `user-guide` | End with a troubleshooting table | The judge calls the table dense or redundant in some losses |
| `api-design` | Fixed 7 sections, no added sections, no test links | No skill output has test cases. The judge names test cases in all 9 losses |
| `api-design` | One owner for each fact, with `TBD-n` markers | The judge says that readers must look up `TBD-n` codes and gather scattered rules |
| `api-design` | A name that is a URL part has type `string` | `booking_id` as `string` causes nearly all the claim errors. A developer may find this type reasonable, so check the rule and the judge |
| `tech-blog` | Open on one event, and do not repeat facts from the opening | The judge prefers an opening that gives the full cause |
| `tech-blog` | Add a call to action only when the brief asks | The judge prefers a closing checklist. No skill output has a code block, and 5 of 9 outputs without the skill do |
| `common` | Add a heading only when the text is long. Close on the reader's action | The judge prefers labelled actions near the top in the English and Japanese losses |

## Failed and invalid calls

| Part | Saved results | Failed | Invalid |
|---|---|---|---|
| Outputs | 108 | 0 | 0 |
| Judge calls | 108 | 0 | 0 |
| Trigger calls | 93 | 0 | 0 |

No pair was left out. Recorded cost: $8.09 for writing, $2.81 for judging and $1.27 for triggers, or $12.16 in total. The true total is higher: 62 trigger calls stopped as soon as a skill loaded, so they report no cost.

## Limits

- **Small sample.** Each skill has one messy story in three languages, with three repeats. `common` has one more story for rewrites. The 9 pairs of a skill are not 9 independent tests.
- **Simulated briefs.** We wrote them to look like real notes. No real user wrote them.
- **One harness and one writer.** Every output comes from `claude-sonnet-5-6` in Claude Code 2.1.319. Other models may gain more or less from the skills.
- **One model family.** The judge is `claude-opus-5-6`. It may share tastes with the writer.
- **Judge bias.** The judge may prefer longer, more complete outputs. In `api-design`, outputs without the skill hold 5,500 counted units against 3,020 with it. The skills aim for short text, so this matters.
- **A skill rule in the essay answer key.** The key lists "Ending with a stated lesson" as a trap, and the `essay` skill bans that ending. The brief itself mentions a life lesson, so this is a style choice, not a wrong claim. It is the only source of the claim errors without the skill, and it favors the skill. Without the two pairs that hold those errors (`essay-messy-en.1` and `.2`), the count is 5 wins, 0 losses and 2 ties. A [second judging without the trap](../v3-essay-rejudge/README.md) gave 6 wins, 0 losses and 3 ties, so the result stays "keep". The blind sheet still shows the trap in its `essay` items. Ignore that line when you fill it in.
- **Invented detail in essays.** The judge was told not to list implied detail in an essay. The skill outputs add detail that the brief lacks, such as the smell of glue. The claim count for `essay` does not cover it.
- **Reports removed.** The judge did not see the `<!-- report -->` notes that some skill outputs add after the document.
- **No human check.** See the top of this page.

## Files

| File | Holds |
|---|---|
| `<case>.none.<n>.md`, `<case>.skills.<n>.md` | Raw outputs without and with the skills, repeat `n` |
| `run-meta.json` | Model, versions, cost, time and loaded skills for each output |
| `judgments.json`, `summary.json` | Every judge reply, then the counts and the result for each skill |
| `triggers.json` | Trigger calls and hit rates |
| `compliance.json` | Checker results from `evals/score.py`. They do not affect the results above |
| `human-sheet.md`, `human-key.json`, `human-score.json` | Blind sheet (not filled in), its key, and its score |
| `pilot/` | The pilot run. Its pairs are not counted here |
