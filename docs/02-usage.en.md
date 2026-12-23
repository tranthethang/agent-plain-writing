# Usage

Ask in plain words and give a good brief. Name a sub-skill such as `agent-plain-writing-api-design` when you know the type, or use `agent-plain-writing-common` when the type is unclear:

```
Use agent-plain-writing-common to shorten this text: ...
Use agent-plain-writing-user-guide to write a user guide in Japanese from these notes: ...
Rewrite this API design in English. Use the api-design template. Mark missing facts as `TBD-n`.
Shorten this tech blog post. My own paragraph is attached as the model for rhythm.
```

Each file in `shared/doc-types/` lists the brief the AI needs for that type: summary, main points, reader, a sample of your own writing, words to use or avoid. The AI leaves a missing fact out, or asks when the piece cannot work without it.

## Workflow the skills follow

1. Pick the output language (`vi`, `en`, `ja`). It is the language of the text produced, not of the prompt.
2. Run `check_style.py --rules` (and `--scaffold` for `api-design` or `user-guide`), read `profile.md`, and read `examples/<type>.md` only when no author sample is given.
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
| API design (one endpoint) | `plain` | `api-design`, `agent-plain-writing-api-design` | `shared/doc-types/api-design.md` |
| User guide | `plain` | `user-guide`, `agent-plain-writing-user-guide` | `shared/doc-types/user-guide.md` |
| Anything else (short notice, announcement) | `plain` | `common`, `agent-plain-writing-common` | `shared/doc-types/common.md` |

Anything else goes to `common` (`plain` family, `shared/doc-types/common.md`, `languages/<lang>/examples/common.md`).

For `api-design`, the AI uses a fixed template of seven sections. When the brief lacks a fact, it writes `TBD-n` only for a gap the brief names or one that blocks implementation. Known field types (from the brief, glossary, allowed-value enum, or id list) are written directly without `TBD-n`. Each `TBD-n` has one question under Open items, and no two `TBD-n` ask the same question.

Next: [03-checker](03-checker.en.md).
