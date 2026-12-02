# Plain writing

Works in Vietnamese (`vi`), English (`en`) and Japanese (`ja`). This skill handles one document type and uses one of two voice families: `plain` or `creative`.

## Who owns what

Each rule has one owner. Read a rule in its owner file, not in a copy.

| Owner | Owns |
|---|---|
| This file, from "Workflow" to "Extend the skill" | The workflow and the core rules that hold for every type and every language |
| The voice family and type sections at the end of this file | Everything that depends on the type: voice, structure, length policy, sentence rhythm, and the kinds of phrases to ban |
| `languages/<lang>/` | Everything that depends on the language: the unit, numeric limits (`profile.json`), the actual banned phrases (`banned.txt`, `banned-guide.md`), grammar traps, pronoun and level words, terms (`terms.txt`), and examples |

**When two owners disagree:**

- On limits and structure, the type section wins over the core rules.
- On words and grammar, `languages/<lang>/` wins over the type section.
- On how much a text may add beyond the source (reasoning, reactions, inner thoughts), the voice family section and the type section win over the core rules. The facts in core rule 5 never change.
- Every limit that has a key in `profile.json` comes from `profile.json`. No other file repeats it.
- `limits` in `PLAIN-WRITING.md` override `profile.json` for that project. The checker warns when a project limit is above 1.5 times the profile value.

## Workflow

Run the autonomous four-stage editorial workflow without pausing mid-run for human approval. Log each handoff with `writing_run.py` (or pass `--no-run` for automated evals or no-log runs).

0. **Check for `PLAIN-WRITING.md`** in the project root (template: `templates/PLAIN-WRITING.example.md`). If `PLAIN-WRITING.md` exists, read it and let it win on voice and terms. Use `default_lang` and `default_type` to skip the questions in steps 1 and 2.
1. **Pick the output language** (`vi`, `en` or `ja`) and **read the type files.** The language is the language of the text you produce, not the prompt. Read `languages/<lang>/profile.json`, `languages/<lang>/profile.md`, `languages/<lang>/examples/{{type}}.md`, and `languages/<lang>/banned-guide.md`. Read `languages/<lang>/terms.txt` only when the type is `user-guide` or `--non-tech` applies.
2. **Initialize the run.** Run `python3 <skill-dir>/scripts/writing_run.py new --slug <slug> --lang <lang> --type {{type}}` (add `--no-run` to skip creating `.plain-writing/runs/`). Record the reader, goal, and source facts in `00-brief.md`. If reader details are missing and you cannot ask, state your assumption outside the document (or mark `TBD-n` inline in specs).
3. **Stage 1 — Pitch & Outline (`10-pitch.md`).** Fill in the type-specific planning frame generated in `10-pitch.md` (angle, tone, and scenes or sections for narrative types; main takeaway or task, person, and fact or step list for notices and guides; endpoint, actors, rule ownership map, and `TBD-n` gaps for specs). In `creative`, fix the scenes, not every sentence. Log the handoff: `writing_run.py stage <run> pitch`.
4. **Stage 2 — Draft (`20-draft.md`).** Write continuously from the outline using the core rules and the type's voice, structure, and natural rhythm. Never put every sentence on its own line, and never chop sentences into uniform lengths. Log the handoff: `writing_run.py stage <run> draft`.
5. **Stage 3 — Editorial Self-Review (`30-edit-review.md`).** Run `writing_run.py stage <run> review` (which invokes `check_style.py` and appends `## Style Check` to `30-edit-review.md`). Review the draft against both `## Style Check` and the pre-seeded `## Review Lens` checklist for the type: cut repetition, check facts against the brief, and verify cadence.
6. **Stage 4 — Final (`40-final.md`).** Revise into `40-final.md`, re-run `check_style.py` until clean (exit `0`), and close the run with `writing_run.py done <run>`.
7. **Report** two things outside the generated text: the result, and what you had to guess. Never prepend or append `Result:`, `Guesses:`, or `**推測したこと:**` lines inside the document. Send the report as a second message when you can. Otherwise end the document, add one line `<!-- report -->`, then the report, and keep it out of the file that the checker reads. When you guessed nothing and added nothing, write no report and no marker. In specs, mark missing details inline with `TBD-n`.

## Core rules (both families, all languages)

Rules are split into two layers:

### Layer 1: Hard rules (non-negotiable)

| # | Rule | Limit |
|---|---|---|
| 1 | No invention | Add no number, event, person, place, technical spec, or outcome that is not in the source. Do not place two numbers with different units or time periods next to each other as a comparison; keep both numbers and narrow the claim to what they support. How much else a text may add (reasoning, reactions, inner thoughts) is set by its voice family |
| 2 | Banned slop phrases | Zero hits from `banned-guide.md` (the all-types section plus the section for the type) |
| 3 | Consistency | One concept, one name. One register for the whole text |
| 4 | Concrete verbs, active voice | "send", not "perform the sending of" |

### Layer 2: Contextual guidance (rhythm and structure)

| # | Rule | Guidance |
|---|---|---|
| 5 | Natural sentence rhythm | Vary sentence length for natural cadence instead of writing uniform, choppy sentences. `sentence` and `paragraph` in `profile.json` are soft targets; the checker warns above the soft target or on monotonous cadence, and fails only above the hard ceiling (`1.5x`). When the user provides an author sample, imitate its rhythm and word choice |
| 6 | Opening and closing | Start directly in the event, conclusion, or task. End when the point lands, with no recap or empty thanks |

## Patterns to avoid

`middle_dot`, `curly_quotes` (where enabled), and `count_opening` are strictly banned in all types. `dash`, `negative_parallel`, and `question_run` are strictly banned in `api-design`, `user-guide`, and `common`; in `tech-blog` and `essay`, controlled use is allowed up to `controlled_patterns.max_per_doc` in `profile.json` (the checker warns, and fails only above the threshold).

- **Negative parallelism.** State what the thing is instead of contrasting what it is not.
  - Bad: "This is not just a refactor, it is a new foundation."
  - Good: "This refactor splits the state by form."
- **Count opening.** Start with the first point instead of announcing how many items follow.
  - Bad: "Three things to know before deploying."
  - Good: "Run the migration before deploying the worker."
- **Fake agency.** Name the person or process that acts instead of making a document or concept act.
  - Bad: "This architecture decides how requests flow."
  - Good: "The router sends each request to a worker."
- **Slogan headings and catchy labels.** Use a plain heading that names the topic.
  - Bad: "## The hidden cost of convenience"
  - Good: "## Why shared state slowed the form"
- **Invented hyphenated adjectives.** Use plain words instead of coining compound modifiers.
  - Bad: "a future-proof, developer-centric workflow"
  - Good: "a workflow that developers can extend"
- **Rhetorical question chains.** Never place two or more question sentences in a row. State the point directly.
  - Bad: "Why did it fail? Could the cache be stale?"
  - Good: "The job failed because the cache held yesterday's key."
- **Em dashes, en dashes, and middle dots.** Use a period, a comma, "and", or "to" instead of an em dash (U+2014), an en dash (U+2013), or a middle dot (U+00B7).
  - Bad: "Shared values [em dash] the user and the language [em dash] stayed global."
  - Good: "Shared values, the user and the language, stayed global."
- **Heading case and decorative bold.** Write headings in sentence case, and use bold only for UI labels or table headers.
  - Bad: "## Key Benefits Of **Fast** Caching"
  - Good: "## Benefits of caching"

## When the reader is outside the field

Common failure: the AI "translates" every technical detail into plain words. The result is three times longer and still unclear. Do the opposite:

1. Pick **at most 3 ideas** the reader needs.
2. For each idea, say **what the reader gets or can do**. Drop the internal mechanism.
3. Test each sentence: if you delete it, will the reader fail at something or misunderstand something? If not, delete it.

## Cutting order for long drafts

1. Sentences that repeat an earlier idea.
2. Sentences that explain internal mechanism.
3. The second and later examples.
4. Adjectives and adverbs.
5. Empty opening and closing.

For `tech-blog` and `essay`, keep human context, reasoning, and tension instead of cutting down to a bare fact list. In `essay`, also keep the narrator's inner thoughts and the sensory detail each scene needs.

## When editing existing text

- Keep meaning, proper names, numbers, paths and code unchanged.
- Add no new information. List ambiguous spots at the end so the author can decide.
- Give a table "original → revised → reason" if the user wants to learn from the edit.

## Final checklist

- [ ] The script reports no violations.
- [ ] One idea per paragraph, one idea per sentence.
- [ ] No banned phrase from `banned-guide.md`. No empty adjective.
- [ ] None of the patterns in "Patterns to avoid" appear.
- [ ] Jargon is within the limit. Each term is explained or replaced.
- [ ] The type section's checklist passes.
- [ ] Every number, event and outcome appears in the user's source. In `essay`, every inner thought that the brief does not give is reported outside the text.
- [ ] Register is consistent.
- [ ] Guesses are reported outside the generated document (or marked `TBD-n` inline in specs).

## Check with the script

`<skill-dir>` is the folder that holds `SKILL.md`.

```
python3 <skill-dir>/scripts/writing_run.py new --slug <slug> --lang en --type {{type}}
python3 <skill-dir>/scripts/writing_run.py stage <run> review
python3 <skill-dir>/scripts/writing_run.py done <run>
python3 <skill-dir>/scripts/check_style.py draft.md --lang en --type {{type}}
python3 <skill-dir>/scripts/check_style.py draft.md --lang ja --type {{type}}
python3 <skill-dir>/scripts/check_style.py draft.md --lang vi --type {{type}} --config PLAIN-WRITING.md
python3 <skill-dir>/scripts/check_style.py draft.md --lang en --type {{type}} --non-tech
```

- `writing_run.py`: manages `.plain-writing/runs/{YMD}-{id}-{slug}/` and `events.jsonl` across `new`, `stage` (`brief`, `pitch`, `draft`, `review`, `final`), `status`, and `done`. Pass `--no-run` to skip creating run directories and logs (for automated evals or no-log runs).
- `--lang`: `vi`, `en`, `ja` (optional if `default_lang` is set in `PLAIN-WRITING.md`). `--type`: `{{type}}` for this skill (defaults to `default_type` in `PLAIN-WRITING.md` or `common`).
- `--short-brief`: use `length_short` (a lower ceiling) for a type that has it (only `tech-blog` has it).
- `--config <path>`: path to a `PLAIN-WRITING.md` config file. By default, the script searches the current folder and then its parents (stopping at `.git`).
- Units differ by language: Vietnamese counts syllables (tiếng), English counts words, Japanese counts characters (字). The unit is set in `profile.json`.
- `check_style.py` checks soft-ceiling sentence and paragraph lengths (warning above the soft limit, failing above the `1.5x` hard ceiling), sentence-length rhythm variance, banned phrases, type-scoped pattern checks (`dash`, `middle_dot`, `curly_quotes` when enabled, `count_opening`, `negative_parallel`, `question_run`), jargon count, and text length. It does **not** judge whether the voice is good.
- Edit `banned.txt` and `terms.txt` in the language folder to fit your needs.

## Extend the skill

Edit `shared/` in the repository, never a generated copy. Whenever the AI writes a sentence you dislike:

1. Rewrite it the way you want.
2. Add the pair "bad → good" to the section "Your own samples" in the matching `examples/<type>.md` of that language.
3. If one phrase keeps coming back, add it to that language's `banned.txt` and `banned-guide.md`.

Real samples written by you always outweigh samples written by AI.

**Add a language:** create `languages/<code>/` with `profile.md`, `profile.json`, `banned.txt`, `terms.txt`, `banned-guide.md` and `examples/`. The script supports three units (`syllable`, `word`, `char`). No code change is needed.
