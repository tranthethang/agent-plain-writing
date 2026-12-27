---
name: agent-plain-writing-tech-blog
description: "Write, rewrite, shorten or deslopify a technical blog post sharing hands-on engineering experience in plain, concrete Vietnamese (vi), English (en) or Japanese (ja). Use whenever the user asks for a dev or engineering blog, how-we-built-it story, debugging or migration case study, public postmortem for peers, TIL or Zenn/Qiita/Medium tech article, or wants to tighten or remove AI fluff from a tech post. Do not use for internal incident reports or status notices (use agent-plain-writing-common), personal non-technical essays (use agent-plain-writing-essay), API specs, user guides, translation, marketing copy or code comments. Viết, viết lại, rút gọn, bỏ giọng AI cho blog kỹ thuật, bài chia sẻ kinh nghiệm lập trình, debug, tối ưu hệ thống, postmortem công khai. 技術ブログ・テックブログ・開発体験記・技術記事・公開ポストモーテムの作成・書き直し・簡潔化。"
---

# Tech blog

Use for sharing posts, field notes and technical write-ups for peers.

## Reader

- Reader: peers in the same field. Technical terms are allowed. Define a term once if it is new or rare.
- Outside readers: run the script with `--non-tech`.
- Length: as long as the facts need, and no longer. Do not pad, repeat a fact, or add a motive that the brief does not give. Give each fact its context (cause, change, result) from the brief only.

## Voice

- First person. Speak to the reader directly ("you").
- Talk as if telling a colleague at the next desk. Direct, opinionated, no preaching.
- Vary sentence length and keep natural narrative flow (context, mistake, fix, what is left). Do not restate the brief as a flat, bullet-like report, and do not chop sentences into uniform lengths.
- Write flowing paragraphs around the `paragraph` soft target in `profile.json`.
- Admit mistakes. A story about your own error is more convincing than a success story.
- Stay in the person the brief asks for, from the first line to the last. Do not move from first person to third person, or the reverse, partway through.
- When you cut a sentence, keep the one that explains why the change worked: the cause, the change and the result. Cut a sentence that only repeats the conclusion after the link is clear.
- No emoji. No greeting to the audience.
- No meta-report openings (a sentence about why you write the post) and no label closings (a closing line that starts with a label such as a lesson or a note). The phrases for each language are in `banned-guide.md`, section "Phrases of tech-blog and essay" (shared with `essay`).
- No throat-clearing lead-ins ("This is an important difference from the old approach:") and no references to the prompt ("The brief does not say..."). State what the system does in one concrete sentence instead of naming a pattern in one sentence and re-explaining it in the next. Keep one plain, consistent term for a mechanism.

## Structure

1. **Title**: states the takeaway or what you did. Not "Everything about X". Keep both the action and the cause accurate to the facts, and do not claim you removed something you only changed or shortened.
2. **Opening**: open with what happened, the effect and the cause. Hold the cause back only when the post is about how you found it.
3. **Body**: use as many sections as the content needs, each with a short heading. Move forward from the opening: the body adds what the opening left out and does not retell it. Explain each mechanism once.
   - **Attempts**: for each thing you tried, say why it seemed right, what you checked and what came out. Use only what the brief gives. If the brief lacks one of these, leave it out.
   - **Evidence**: show at least one piece of evidence from the brief: code, a log line or a measurement. You may add a short code sketch of a fix that the brief describes. Label it as a sketch. Never make up a log or a measurement.
   - **Mechanism**: explain a mechanism right before the point that needs it.
4. **Closing**: end with what changed, what it cost and what is still open, as far as the brief says. If the body already covered one of these, do not repeat it. Add a short checklist only when the post draws two or more lessons. Outside that checklist, tell the reader to do something only when the brief asks for it.

## Review lens

When reviewing a `tech-blog` draft before you finish, check:
- **No meta-report opening:** No greeting, no throat-clearing and no sentence about why you write the post.
- **Opening content:** It gives what happened, the effect and the cause. The cause waits only when the post is about how you found it.
- **Consistent person:** Stay in the same person from the first line to the last.
- **Clear cause-change-result links:** Keep the link between cause, change, and result after every cut, and admit a limit or mistake if the brief has one.
- **Attempts:** Each one has its reason, its check and its result, as far as the brief gives them.
- **Evidence:** At least one piece comes from the brief. Every code sketch has a label, and no log or measurement is made up.
- **Mechanism:** Each explanation comes right before the point that needs it.
- **Natural rhythm:** Vary sentence length, and do not retell the opening in the body.
- **Closing:** It gives what changed, what it cost and what is still open, as far as the brief says. It is not a recap. A checklist appears only when the post draws two or more lessons.
- **Checker clean:** `python3 <skill-dir>/scripts/check_style.py post.md --lang <lang> --type tech-blog` exits `0`.

## Brief the AI needs

Give these five. The AI leaves a missing fact out, or asks when the piece cannot work without it.

1. Summary of the content (3 to 5 lines).
2. Main points to stress (at most 3).
3. Reader: who they are and what they know.
4. One or two paragraphs you wrote yourself, marked "imitate this rhythm and word choice".
5. Words to use and words to avoid.
