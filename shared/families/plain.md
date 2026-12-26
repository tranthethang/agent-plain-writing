## Voice family

Numeric limits are per language and type. They live only in `languages/<lang>/profile.json`. The type section may relax or tighten a rule. See the Precedence note above for which part wins.

### `plain` (`tech-blog`, `api-design`, `user-guide`, `common`)

One voice: **clear, concrete, natural cadence.**

- **Sentence length and rhythm**: `sentence` in `profile.json` is a soft target (hard ceiling `1.5x`). Vary sentence lengths for natural rhythm rather than chopping every sentence to the same length.
- **Paragraph length**: `paragraph` in `profile.json` is a soft target (hard ceiling `1.5x`), one idea per paragraph.
- **Jargon (reader outside the field)**: `terms` or `non_tech_terms` in `profile.json`. Explain each term in one sentence, or replace it with an everyday word.
- **Examples and metaphors**: One example per section. No metaphors or analogies; describe the thing in literal terms.
- **Evaluative adjectives** ("great", "powerful", "beautiful"): Replace with a number from the source or a visible detail. If the source has no number, add none.
- **Length**: `length` in `profile.json` is a ceiling, under the type's length policy. The checker warns only above it; a shorter text is fine. Never pad to reach it. Never more than 10% over.
- **Nothing added beyond the source**: keep human context, reasoning, and reactions grounded in the brief. In a guide, write `TBD-n <specific question>` or ask. In a spec, write an open question.
