# Customize the skill

`<skill-dir>` is the folder that holds `SKILL.md`. Put every change in `PLAIN-WRITING.md` in the project root, and start from `<skill-dir>/templates/PLAIN-WRITING.example.md`. Do not edit the installed skill folder: an update overwrites it.

- **A writing sample.** Under `## Writing samples`, add a `**Bad:**` line and a `**Good:**` line, or a paragraph you wrote yourself. Your samples outweigh samples written by AI.
- **Voice or wording.** Write it under `## Voice` or `## Terms`.

The checker reads the `plain-writing` JSON block:

| Change | Field |
|---|---|
| Ban a phrase | `banned` |
| Allow a shipped phrase (the whole entry, as `--rules` prints it) | `allow` |
| Count a word as jargon | `terms` |
| Change a limit | `limits.<type>.sentence`, `paragraph`, `terms` or `steps` |

Check the result with `python3 <skill-dir>/scripts/check_style.py --rules --lang <lang> --type <type> --config PLAIN-WRITING.md`.
