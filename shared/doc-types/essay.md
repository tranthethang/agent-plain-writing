---
name: agent-plain-writing-essay
description: "Write, rewrite or shorten a personal, reflective essay in plain, concrete Vietnamese (vi), English (en) or Japanese (ja). Use whenever the user asks for a personal essay, tản văn, reflective piece, memoir vignette or first-person narrative built on a real moment or memory, or wants to cut flowery, abstract or AI-sounding prose from an essay. Do not use for academic or argumentative essays, technical write-ups, dev blogs or engineering experience posts (use agent-plain-writing-tech-blog), fiction, short stories, poetry, pure translation, marketing copy, UI strings or code comments. Viết, viết lại, rút gọn tản văn, bài chia sẻ cảm nhận hoặc câu chuyện đời thường cá nhân (không dùng cho tiểu luận học thuật). 個人エッセイ・随筆・日常の振り返り・個人コラムの執筆・書き直し・簡潔化（技術体験記や学術論文は対象外）。"
---

# Essay (personal, reflective)

Use for personal essays, reflections, and short narrative pieces for general readers.

## Purpose and reader

- Reader: general readers who do not need specialized background.
- Length: open (`length` in `profile.json` is `null`). Stop when the piece lands; do not pad to hit a word count. A piece that only retells the brief summary has not landed yet: each main point needs its own scene (see Structure).

## Overrides to the core rules

- Sentences may run longer (`sentence` in `profile.json` is a soft target), and mixing short sentences in lets the rhythm land.
- Paragraphs follow `paragraph` in `profile.json` as a soft target.
- Ground scenes in concrete sensory details (sight, sound, smell, touch, taste) where the moment calls for it.
- The "No invention" rule, essay reading. The facts stay fixed: do not add an event, a person, a place, a number or an outcome that is not in the brief. The texture may grow:
  - A small sensory detail that the scene already implies, for example the hum of a fan that the brief turns on, the light in a room the brief names, or the tape on a box the brief packs.
  - The narrator's inner voice. Use the thoughts, memories and doubts that the brief gives first. When the brief gives none, add at most two sentences of thought that the scene prompts. Write each as an open question or doubt tied to the scene, never as a lesson or a conclusion. Report every added thought after `<!-- report -->` outside the document body (the "Report" step of the workflow in `SKILL.md`).
- Zero sentences that explain an emotion after the action already showed it. An open thought is not an explanation: it asks or remembers, and it does not conclude.
- Evaluative adjectives are allowed only when paired with a visible detail.

## Voice

- First person. Speak directly, without preaching.
- Keep natural narrative flow (context, tension, shift, landing). Do not restate the brief as a flat report.
- Admit mistakes or doubts when the brief has them. An honest flaw carries more weight than a neat success.
- **Show, do not tell.** Do not write "I was sad". Write what you did or saw.
- **Specific, uncommon details.** "A bowl of cold rice" beats "loneliness".
- **Do not explain the meaning.** Do not close a paragraph with "I realized that...". Let the reader realize it.
- **Vary the rhythm.** Long sentences describe; short sentences land.
- No emoji. No greeting to the audience.
- No meta-report openings (a sentence about why you write the essay) and no label closings (a closing line that starts with a label such as a lesson or a note). The phrases for each language are in `banned-guide.md`, section "Phrases of tech-blog and essay" (shared with `tech-blog`).

## Structure

- **Title**: concrete and specific. Not "Reflections on X".
- **No fixed headings**: write continuous prose with natural paragraph breaks.
- **Opening**: start in a scene, a moment, or a concrete detail.
- **Body**: give each main point of the brief its own scene, with action and concrete detail where the moment needs it. Do not compress a main point into one summary sentence. Before the shift, let the reader feel the tension through a brief fact (the empty days, the box not yet opened), not through a named feeling.
- **Closing**: close on one image or one action, not a lesson or summary. Do not restate the feeling that a main point names (for example, "the room felt like home"); show the action that makes the reader feel it.

## Review lens

When reviewing an `essay` draft before you finish, check:
- **Showing over telling:** Give each main point its own scene with concrete action and implied sensory detail; never name a feeling without an action or detail, and never invent an event, person, place, number, or outcome.
- **No explained or moralizing ending:** Never end a paragraph by explaining the meaning; close on one image or action, not a lesson, label closing, or restated feeling.
- **Open inner voice:** Use thoughts from the brief, or add at most two open thoughts or doubts (never conclusions) and report each outside the text.
- **Varied cadence and no headings:** Mix longer descriptive sentences with short landing sentences; use no fixed section headings.
- **No banned openings or phrases:** Zero meta-report openings, label closings, or `[all]` / `[tech-blog,essay]` banned phrases.
- **Checker clean:** `python3 <skill-dir>/scripts/check_style.py essay.md --lang <lang> --type essay` exits `0`.

## Brief the AI needs

1. Event, memory, or question at the center (3 to 5 lines).
2. Tone (warm, quiet, ironic, sharp).
3. One or two passages you like, marked "imitate this rhythm and word choice".
4. What must not happen or must not be said.
5. Inner material: what you thought, remembered or doubted at the time. Without it, the AI adds at most two open thoughts and reports them outside the text.
