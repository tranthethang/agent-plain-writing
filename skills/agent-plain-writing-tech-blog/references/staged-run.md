# Staged run (only on request)

`<skill-dir>` is the folder that holds `SKILL.md`. Use a staged run only when the user asks for a run or a log. It writes the same text as the workflow in `SKILL.md`, and it keeps each stage in `.plain-writing/runs/{YMD}-{id}-{slug}/` with a log in `events.jsonl`. Git ignores `.plain-writing/`.

```
python3 <skill-dir>/scripts/writing_run.py new --slug <slug> --lang <lang> --type <type>
python3 <skill-dir>/scripts/writing_run.py stage <run> review
python3 <skill-dir>/scripts/writing_run.py done <run>
```

Start with `new`, and record the reader, goal, and source facts in `00-brief.md`. Then work through four stages without pausing for approval:

1. **Pitch and outline (`10-pitch.md`).** Fill in the planning frame for the type. Log it with `stage <run> pitch`.
2. **Draft (`20-draft.md`).** Write from the outline. Log it with `stage <run> draft`.
3. **Review (`30-edit-review.md`).** Run `stage <run> review`. It checks `20-draft.md` and adds the result under `## Style Check`. Review the draft against that result and the `## Review Lens` list.
4. **Final (`40-final.md`).** Write the revised text. Run `python3 <skill-dir>/scripts/check_style.py <run folder>/40-final.md --lang <lang> --type <type> --source <run folder>/00-brief.md` until it is clean, then run `done <run>`. It checks `40-final.md` and closes the run only when the text is clean.

- `review` and `done` return the checker code, so act on it as in the "Check and fix" step of `SKILL.md`. They also exit `2` when the file to check is missing or empty.
- `done` accepts `--non-tech`, `--short-brief`, and `--config`, and passes them to the checker.
- `stage <run> review --no-run --file <file> --lang <lang> --type <type>` checks the file and returns the checker code, but writes no file and no log. `<run>` can be any word. With `new`, `done`, and the other stages, `--no-run` does nothing except print a line.
- `status <run>` shows the current stage.
