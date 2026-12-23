---
name: agent-plain-writing-tech-blog
description: "Write, rewrite or shorten a technical blog post sharing hands-on engineering experience in plain, concrete Vietnamese (vi), English (en) or Japanese (ja). Use whenever the user asks for a dev or engineering blog, how-we-built-it story, debugging or migration case study, public postmortem for peers, TIL or Zenn/Qiita/Medium tech article, or wants to tighten a wordy tech post. Do not use for internal incident reports or status notices (use agent-plain-writing-common), personal non-technical essays (use agent-plain-writing-essay), API specs, user guides, translation, marketing copy or code comments. Viết, viết lại, rút gọn blog kỹ thuật, bài chia sẻ kinh nghiệm lập trình, debug, tối ưu hệ thống. 技術ブログ・テックブログ・開発体験記・技術記事の作成・書き直し・簡潔化。"
---

# Tech blog

Use for sharing posts, field notes and technical write-ups for peers.

## Reader and length

- Reader: peers in the same field. Technical terms are allowed. Define a term once if it is new or rare.
- Outside readers: run the script with `--non-tech`.
- Length: the `length` range in `languages/<lang>/profile.json` is a ceiling. When the source holds few facts, use `length_short` instead, and run the script with `--short-brief`. A brief whose facts fill fewer than about 150 words counts as few. Do not pad, repeat a fact, or add a motive that the brief does not give. Give each fact its context (cause, change, result) from the brief only.

## Voice

- First person. Speak to the reader directly ("you").
- Talk as if telling a colleague at the next desk. Direct, opinionated, no preaching.
- Vary sentence length and keep natural narrative flow (context, mistake, tension, fix, lesson). Do not restate the brief as a flat, bullet-like report, and do not chop sentences into uniform lengths.
- Write flowing paragraphs around the `paragraph` soft target in `profile.json`.
- Admit mistakes. A story about your own error is more convincing than a success story.
- Stay in the person the brief asks for, from the first line to the last. Do not move from first person to third person, or the reverse, partway through.
- When you cut a sentence, keep the one that explains why the change worked: the cause, the change and the result. Cut a sentence that only repeats the conclusion after the link is clear.
- No emoji. No greeting to the audience.
- No meta-report openings (a sentence about why you write the post) and no label closings (a closing line that starts with a label such as a lesson or a note). Start directly in the event or conclusion. The phrases for each language are in `banned-guide.md`, section "Phrases of tech-blog and essay" (shared with `essay`).
- No throat-clearing lead-ins ("This is an important difference from the old approach:") and no references to the prompt ("The brief does not say..."). State what the system does in one concrete sentence instead of naming a pattern in one sentence and re-explaining it in the next. Keep one plain, consistent term for a mechanism.

## Structure

1. **Title**: states the takeaway or what you did. Not "Everything about X". Keep both the action and the cause accurate to the facts, and do not claim you removed something you only changed or shortened.
2. **Opening**: start directly in one concrete event or conclusion.
3. **Body**: 3 to 5 sections, each with a short heading. Use *claim → example or story → lesson* when a section has its own example, not as a template that forces repeating the opening's incident or numbers. Move forward from the opening: state each fact or number once, explain each mechanism once, and keep a section to one short paragraph if it only has one point.
4. **Closing**: end with one concrete action or takeaway for the reader. Never recap earlier sections, summarize the incident, or restate the steps you just explained.

## Review lens

When reviewing a `tech-blog` draft before you finish, check:
- **No meta-report opening:** Does the post start directly in one concrete event or conclusion without throat-clearing or explaining why you wrote it?
- **No repeated opening numbers:** Are facts, metrics, and mechanisms stated once rather than echoed across body sections or in a closing recap?
- **Clear cause-change-result links:** Does every fix keep the link between cause, change, and result?
- **Consistent person:** Does the narrator stay in the same person from the first line to the last?

## Brief the AI needs

Give these five. Whatever is missing, the AI will guess.

1. Summary of the content (3 to 5 lines).
2. Main points to stress (at most 3).
3. Reader: who they are and what they know.
4. One or two paragraphs you wrote yourself, marked "imitate this rhythm and word choice".
5. Words to use and words to avoid.

## Checklist

- [ ] The opening is a concrete event or conclusion, not a greeting or meta-report.
- [ ] The narrator stays in the same person from the first line to the last.
- [ ] The sentence that links cause, change and result is still there after every cut.
- [ ] Sentence lengths vary naturally instead of reading like a telegram.
- [ ] One example or story per section, and a section is one main point.
- [ ] No repeated facts from the opening, no padded restatements, and no recap paragraph before the closing.
- [ ] At least one place where the author admits a limit or a mistake (if the brief has one).
- [ ] The closing is one action, not a summary.
- [ ] `python3 <skill-dir>/scripts/check_style.py post.md --lang <lang> --type tech-blog`
