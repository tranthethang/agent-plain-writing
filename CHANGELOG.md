# Changelog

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
