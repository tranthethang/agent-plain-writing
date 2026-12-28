# Changelog

## 3.1.0

### Changed

- `user-guide` has looser rules:
  - One task is one unbroken numbered list. It splits only when the reader moves to a task that is complete on its own.
  - No paragraph goes between steps. A consequence goes inside its step, after the action. When an action cannot be undone, the step starts with the warning.
  - Each problem gets its own small heading, with what the reader sees, the likely cause if the brief has one, and a complete fix. A table is only for fixes that are all one short action.
  - A guide keeps a reason that helps the reader do a step right or fix a problem. It still drops the internal mechanism.
  - A guide adds no problem that the brief does not support or that cannot happen to this reader.
- `--scaffold` for `user-guide` shows one small heading for a problem instead of a table.
- The complete `user-guide` sample and the pairs on warnings and errors are new in all three languages. The Japanese ones still need a native review.

### Removed

- The default limit of 7 steps for `user-guide`. To set a limit for your project, add `"limits": {"user-guide": {"steps": 9}}` to the `plain-writing` block of `PLAIN-WRITING.md`, with your own number.
- The checker's rule that a `user-guide` text needs a table after the steps.

### Added

- Two `user-guide` eval stories in `vi`, `en` and `ja`: a long task with branches, and a technical guide to rewrite.
- An optional reason line for each item on the human sheet. The score ignores it.

Run `v8` measured these rules on two new stories. One human preferred no skill in 7 of 12 pairs, with 4 wins for the skill and 1 tie. Our stop rule for that result is "remove the skill". The skill is still in this version, and its future is open. An AI judge preferred `3.1.0` over `3.0.0` in 11 of 18 pairs. See `evidence/v8/README.md`.

## 3.0.0

### Removed

- The `--short-brief` option of `check_style.py` and `writing_run.py`. It now exits `2`, so drop it from your commands.
- The length range for `tech-blog`: `length` and `length_short` in `profile.json`, and the length warning. The rule against padding stays.
- The warning for the number of `##` sections in `tech-blog`.
- The `short_brief` field of eval cases.

### Changed

- `tech-blog` paragraphs may be longer in `vi`, `en` and `ja`. The soft target is 6 sentences instead of 3, and more than 9 is a violation.
- `tech-blog` has new structure rules, drawn from 15 engineering posts in English and Japanese:
  - Open with what happened, the effect and the cause.
  - For each thing you tried, give the reason, the check and the result.
  - Show at least one piece of evidence from the brief. Label a code sketch as a sketch.
  - Explain a mechanism right before the point that needs it.
  - End with what changed, what it cost and what is still open. A checklist is allowed only when the post draws two or more lessons.
- `tech-blog` posts may have as many sections as the content needs.
- The complete `tech-blog` sample is new in all three languages. The Japanese one still needs a native review.

### Added

- Two `tech-blog` eval stories in `vi`, `en` and `ja`: an incident and a speedup.

No Vietnamese post was among the sources.

Run `v7` measured these rules on two new stories. One human preferred the skill over no skill in 7 of 12 pairs, with 4 losses and 1 tie. That is just below our "keep" limit. An AI judge preferred `3.0.0` over `2.0.0` in 14 of 18 pairs. See `evidence/v7/README.md`.

## 2.0.0

### Removed

- The `api-design` skill (`agent-plain-writing-api-design`). In run `v5`, a human preferred the output without it in 5 of 6 pairs. A request for an API endpoint spec should now load no skill.
- `--type api-design` in `check_style.py` and `writing_run.py`. It now exits `2`. A `PLAIN-WRITING.md` that names `api-design` in `default_type` or `limits` also exits `2`, so remove it there.
- `api_sections` and `api_rules` in `profile.json`, and the checks that only `api-design` used: requirement words, empty table cells, `TBD-n` marks and Mermaid diagrams. `--scaffold` now supports only `user-guide`.
- The 12 `api-design` eval cases.

An update does not delete an installed copy. Remove it with `npx skills remove agent-plain-writing-api-design -g`.

### Changed

- `common` warns on vague words, such as "easily", "linh hoạt" and `柔軟`. They came from `api-design`, where they failed the check. The Japanese word `など` is no longer flagged.
- `common` has three new voice rules. Replace a vague word with the exact condition, amount or speed. Use one requirement word for each level. Write the condition before the result.
- The trigger eval expects no skill for its four API spec requests.
- The `TBD-n` statistics moved from `check_style.py` to `evals/score.py`.

No eval measured the writing quality of the new `common` rules. The moved Japanese words still need a native review.

## 1.2.1

Run `v5` measured version `1.2.0`, before these fixes.

### Fixed

- `api-design`: the complete sample in `vi`, `en` and `ja` now shows a valid uuid for `room_id`, which its table types as `uuid`.
- The shared voice rules no longer tell a spec to write `TBD-n` for every gap. A spec uses an open question, as the `api-design` rules say. The rule for guides is the same as before.

### Removed

- An unused table helper in `check_style.py`.

## 1.2.0

### Changed

- `api-design`: the fixed template of seven sections is now a list of eight suggested sections. They are Overview, Endpoint and request, Permissions and business rules, Success response, Errors, Processing and side effects, Test cases, and Open questions. The writer may rename, merge, drop or add a section.
- `api-design`: the spec now has test cases. They come only from rules in the brief.
- `api-design`: a gap is now an open question in plain words. `TBD-n` is only for a table cell whose missing value blocks implementation.
- `api-design`: a field type appears only when the brief or the glossary gives it. The rule that typed a part of a URL as `string` is gone.
- `--scaffold` for `api-design` prints the eight sections.

### Removed

- `check_style.py` no longer checks these parts of an `api-design` text: the section set and order, the columns and labels of the field table, repeated wording and numbered steps in Processing, and the text of Side effects.
- `api_rules` in `profile.json` keeps only `rfc_forbidden`.

## 1.1.0

### Changed

- `user-guide`: when a long procedure is split under several headings, the step numbers now continue from one part to the next. A separate task starts again at 1. The step limit for each part is the same as before.

## 1.0.0

First versioned release. Each installed `SKILL.md` shows its version in `metadata.version`.

### Upgrade from an earlier copy

- The router skill `agent-plain-writing` is gone. An update does not delete it, so remove it yourself:

  ```bash
  npx skills remove agent-plain-writing       # project install
  npx skills remove agent-plain-writing -g    # global install
  ```

- The type `blog` is now `tech-blog`. There is no alias: update `default_type` and `limits` in your `PLAIN-WRITING.md`.
- Keep your own rules and samples in `PLAIN-WRITING.md`, not in the installed skill folder.

### Changed

- The checker does not match banned phrases inside quotes. In `user-guide` it also skips bold text, such as screen labels.
- Some words with a literal use now give a warning, not a violation: `matters`, `landscape`, `quietly`, `secure` (`api-design`), `hạng mục`, `phù hợp` (`api-design`), `強力な` and `安全に` (`api-design`). The Japanese changes await native review.
- The workflow checks numbers against the source with `--source`, and asks the agent to check each claim.
- The `api-design` examples and the `user-guide` scaffold now agree with the type rules.
- The minimum Python version is 3.9.

### Added

- `allow` list in `PLAIN-WRITING.md`, to exempt a shipped phrase.
- "Writing samples" section in the `PLAIN-WRITING.md` template.

### Fixed

- `--source` treats `10,000`, `10.000` and `10000` as the same number, and also `1.5` and `1,5`.
- `--source` accepts a draft number that the source holds inside code, such as `` `limit=50` `` or a JSON sample.
