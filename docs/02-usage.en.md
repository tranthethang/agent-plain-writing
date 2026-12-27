# Usage

Ask in plain words and give a good brief. Name a sub-skill such as `agent-plain-writing-user-guide` when you know the type, or use `agent-plain-writing-common` when the type is unclear:

```
Use agent-plain-writing-common to shorten this text: ...
Use agent-plain-writing-user-guide to write a user guide in Japanese from these notes: ...
Rewrite this release note in English. Tell me which facts are missing.
Shorten this tech blog post. My own paragraph is attached as the model for rhythm.
```

Each file in `shared/doc-types/` lists the brief the AI needs for that type: summary, main points, reader, a sample of your own writing, words to use or avoid. The AI leaves a missing fact out, or asks when the piece cannot work without it.

## Workflow the skills follow

1. Pick the output language (`vi`, `en`, `ja`). It is the language of the text produced, not of the prompt.
2. Run `check_style.py --rules` (and `--scaffold` for `user-guide`), read `profile.md`, and read `examples/<type>.md` only when no author sample is given.
3. Find the reader. Ask one question if unclear.
4. Outline, for texts longer than about 400 words.
5. Draft.
6. Edit in a separate pass: run `check_style.py` with `--source` pointing at a file of the source facts, fix violations using inline hints, compare each claim with the source (actor, action, cause, result), and review against `## Review lens`.
7. Report the result and what had to be guessed. The report goes outside the document.

## Document types

| Type | Family | `--type` and sub-skill | Rules file |
|---|---|---|---|
| Tech blog | `plain` | `tech-blog`, `agent-plain-writing-tech-blog` | `shared/doc-types/tech-blog.md` |
| Essay (personal, reflective) | `creative` | `essay`, `agent-plain-writing-essay` | `shared/doc-types/essay.md` |
| User guide | `plain` | `user-guide`, `agent-plain-writing-user-guide` | `shared/doc-types/user-guide.md` |
| Anything else (short notice, announcement) | `plain` | `common`, `agent-plain-writing-common` | `shared/doc-types/common.md` |

Anything else goes to `common` (`plain` family, `shared/doc-types/common.md`, `languages/<lang>/examples/common.md`).

No skill covers an API endpoint spec. The `api-design` skill was removed in version `2.0.0`, because the model without it did better in the evals (see [06-limitations](06-limitations.en.md)).

Next: [03-checker](03-checker.en.md).
