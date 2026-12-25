# Checker script

```bash
python3 skills/agent-plain-writing-tech-blog/scripts/check_style.py draft.md --lang en --type tech-blog
python3 skills/agent-plain-writing-api-design/scripts/check_style.py spec.md  --lang ja --type api-design
python3 skills/agent-plain-writing-user-guide/scripts/check_style.py guide.md --lang vi --type user-guide
python3 skills/agent-plain-writing-tech-blog/scripts/check_style.py post.md  --lang en --type tech-blog --non-tech
```

| Option | Values |
|---|---|
| `--lang` | `vi`, `en`, `ja`. Optional if `default_lang` is set in `PLAIN-WRITING.md` |
| `--type` | `tech-blog`, `essay`, `api-design`, `user-guide`, `common`. Default: `default_type` or `common` |
| `--non-tech` | Limit jargon to 3 terms. The `user-guide` type always applies a jargon limit |
| `--config` | Path to a `PLAIN-WRITING.md` file. Default: search the current folder, then its parents (stopping at `.git`) |
| `--short-brief` | Use `length_short` for a type that has it (for example `tech-blog`) |
| `--source` | Path to a source brief file. Flags numeric tokens in the draft missing from the source (exits `2` if not found) |
| `--rules` | Print compact limits, controlled pattern thresholds, active banned/warn phrases (including project `banned` phrases from `PLAIN-WRITING.md`), and project `terms` for `(lang, type)` and exit `0` |
| `--scaffold` | Print a localized Markdown skeleton for `api-design` or `user-guide` and exit `0` (exits `2` for unsupported types) |

Exit codes: `0` clean, `1` violations, `2` usage, config, or checker error. Exit `2` is not a reason to change the text: fix the command or the config. `--type blog` was removed and exits `2`; use `--type tech-blog` instead.

## What it checks

- Sentence length, paragraph length, banned phrases (with inline `-> use:` replacement hints from `banned-guide.md`), jargon count, text length. A text longer than the upper length limit prints a warning and does not change the exit code. A shorter text is fine; never pad.
- Number grounding when `--source <brief.md>` is passed. `10,000`, `10.000` and `10000` are equal, and so are `1.5` and `1,5`. Numbers inside code in the source count as sourced. Unit conversions, number words, `5万` and other time formats are not matched: write the number in the source form.
- Report labels (such as `Result:`) at the start of any line outside code blocks.
- Line breaks made with trailing spaces.
- Pattern checks configured in `profile.json`: em and en dashes, middle dots, curly quotes (enabled for `en` only), count openings at paragraph start, negative parallelism, and consecutive question sentences.
- Formatting and prose structure: emoji ban in `tech-blog`/`essay`, bold markup in headings, English Title Case heading warnings, `##`/`###` section headings in `essay`, `common` opening paragraph length (> 2 sentences) and staccato warnings (3+ consecutive 1-sentence paragraphs), and `tech-blog` `##` section count outside `[3, 5]` on full posts.
- For `api-design`: the template sections and their order, DTO column order and `Direction`/`Required` labels, forbidden RFC 2119 synonyms, Processing boilerplate repetition warning, numbered steps alongside `Execution order: TBD-n`, `Side effects` prose around `None`, Mermaid node-count warning (< 3 nodes), bare `TBD` marks, empty table cells, and that each `TBD-n` has one question. A text with no template heading gets a warning, and its structure is not checked.
- For `user-guide`: the step count under each heading (`steps` in `profile.json`) and a troubleshooting table after the steps.
- Empty or whitespace-only files (zero remaining text after removing code blocks and frontmatter) are reported as violations (exit `1`).
- Before matching banned phrases, warnings, and jargon terms, runs of whitespace and line breaks collapse to a single space. For `vi`, old-style syllable-end tone placements (such as `oá` and `uỳ`) normalize to the canonical form in `banned.txt`.

It skips code blocks, tables and headings. For `api-design`, it checks each table cell for sentence length. It checks list items for sentence length, but not for paragraph length.

## Which text phrase matching covers

- Banned and warning phrases inside quotes (`"…"`, `“…”`, `「…」`, `『…』`) on one line are not matched.
- In `user-guide`, bold text is not matched either, because screen labels are bold. Other types still match it.
- A `[warn]` header in `banned.txt` warns for every type. `[warn,api-design]` warns for that type only. A warning does not change the exit code.
- `allow` in `PLAIN-WRITING.md` removes a shipped phrase from the check and from `--rules`. It matches a whole entry. A phrase in your own `banned` list stays banned.

## What it does not check

Voice, facts, and whether a sentence is natural. It is mechanical. A clean result means the counts pass, not that the text is good.

## Units

| Language | Unit | `tech-blog` sentence limit |
|---|---|---|
| `vi` | syllables (*tiếng*) | 28 (about 20 words) |
| `en` | words | 20 |
| `ja` | characters (字), punctuation and spaces excluded | 60 |

Limits for every type are only in each language's `profile.json`. The table above mirrors the `tech-blog` row.

Next: [04-customize](04-customize.en.md).
