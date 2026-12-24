# Changelog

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
