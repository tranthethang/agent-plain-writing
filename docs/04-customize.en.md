# Customize

## For users

Put your changes in `PLAIN-WRITING.md` in your project root. Do not edit the installed skill folder: an update overwrites it. Start from `templates/PLAIN-WRITING.example.md` in any installed skill (in this repository, `shared/templates/`).

The checker looks for the file in the current folder, then in each parent folder, and stops at the first folder that holds `.git`. It reads the JSON block, which needs the ` ```plain-writing ` fence. An unknown field, type or limit exits `2`. The AI reads the Markdown sections.

| Change | Where |
|---|---|
| Default language and type | `default_lang`, `default_type` |
| Ban a phrase | `banned` |
| Exempt a shipped phrase | `allow` |
| Count a word as jargon | `terms` |
| Change a limit | `limits` |
| Your own writing samples | `## Writing samples` |
| Voice and wording | `## Voice`, `## Terms` |

## For contributors

- **Edit `shared/` only.** After an edit, run `python3 scripts/sync_shared.py` to rebuild the sub-skills. Never edit a generated `SKILL.md` or a copy in `skills/`. Run `git config core.hooksPath .githooks` once, so the `pre-commit` hook stops a commit that leaves them out of date.
- **Shipped samples.** Each `examples/*.md` file ends with a "Your own samples" section. Paste a sentence the AI wrote badly and your rewrite.
- **Banned phrases.** Add the phrase to `banned.txt` and to `banned-guide.md` in the same language folder. A header such as `[tech-blog,essay]` shares one phrase list between types. `[warn]` or `[warn,<type>]` makes it a warning.
- **Limits.** Edit `profile.json`. If a limit changes, update the Units table in `README.md`, and [03-checker](03-checker.en.md) for `tech-blog`.
- **A new language.** Create `shared/languages/<code>/` with `profile.json`, `profile.md`, `banned.txt`, `banned-guide.md`, `terms.txt` and the five files in `examples/`. The checker supports three units: `syllable`, `word`, `char`. Fill in `api_sections` and `api_rules` in `profile.json`. For a localized `--scaffold`, add the language to `_SCAFFOLD_TEXT` in `check_style.py`; without it the English column names are used. Then update `shared/skill-core.md`, `README.md`, these docs and the tests that list the languages. See `AGENTS.md`.
- **Version.** Add a `## X.Y.Z` entry at the top of `CHANGELOG.md`, then run the sync script.

Next: [05-evals](05-evals.en.md).
