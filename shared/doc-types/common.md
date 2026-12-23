---
name: agent-plain-writing-common
description: "Write, rewrite or shorten a short notice, announcement, release note, changelog, internal incident or status update, unclear plain-text request, or remove AI-sounding fluff from an agent reply or pasted text in Vietnamese (vi), English (en) or Japanese (ja). Use as the fallback whenever the user asks to write, rewrite, shorten or deslopify text and no specialized sub-skill fits. Do not use for a tech blog, personal essay, API endpoint spec or end-user guide (load that sub-skill directly), or for pure translation, fiction, poetry, marketing copy, UI strings or code comments. Viết, viết lại, rút gọn thông báo, ghi chú phát hành, cập nhật sự cố, tin nhắn nội bộ, bỏ giọng AI, hoặc viết văn bản ngắn khi chưa rõ loại. お知らせ・リリースノート・障害連絡・社内メッセージ・種類が未定の短文作成やAIっぽい文章の書き直し。"
---

# Common

Use for any text that no other type fits: a short technical notice, an announcement, a release note, an internal message, or an unclear write/rewrite/shorten request. This type is the fallback.

If the request clearly matches a specialized type, hand off to that sub-skill instead:

| Request | Sub-skill |
|---|---|
| Technical experience post | `agent-plain-writing-tech-blog` |
| Personal, reflective essay | `agent-plain-writing-essay` |
| Single API endpoint spec | `agent-plain-writing-api-design` |
| Step-by-step end-user guide | `agent-plain-writing-user-guide` |

## Reader and length

- Reader: whoever the brief names. When the brief names none, write for a reader who knows the subject but not the details.
- Length: no range. Write what the source holds. Do not pad, repeat a fact, or add a motive that the brief does not give.

## Overrides to the core rules

- Follow the person the brief asks for. When the brief names none, write about the subject, not about yourself.
- Stay in one person from the first line to the last.

## Voice

- Start with the content. The opening is at most 2 sentences and holds the main fact. No recap, no greeting, no empty thanks.
- End when the content ends. No closing summary, no restatement of the opening.
- Short, concrete sentences within the `sentence` limit in `profile.json`. One idea per sentence.
- Concrete verbs, active voice, one name for one concept.
- Add no fact, number, reaction or inner thought that the brief lacks.

## Structure

1. **Opening** (at most 2 sentences): the main fact.
2. **Content**: paragraphs within the `paragraph` limit in `profile.json`. Group related impact points (for example, downtime and connection impact) into one natural paragraph instead of splitting every fact into a single-sentence paragraph. Use a list when the items are parallel, and a table when they have the same fields.
3. **End**: stop when the content ends. Add a closing line only when the reader has one action to take.

No fixed headings. Add a heading only when the text is long enough that a reader needs to find a part.

## Review lens

When reviewing a `common` draft before you finish, check:
- **No telegram-style staccato:** Are related facts (such as downtime window and connection impact) grouped into natural paragraphs instead of isolated one-sentence lines?
- **No stiff connectors:** Cut mechanical transitions (`Therefore`, `In addition`, `Furthermore`) and let facts sit side by side.
- **No opening recap:** Does the opening state the main fact directly in at most 2 sentences without greeting or context-setting?
- **No closing summary or thanks:** Does the text stop as soon as the content ends, with no wrap-up or sign-off?

## Reply rewrite mode

Use this mode when the user asks to deslopify or rewrite an agent reply (or the text pasted after the request).

- Target reader: a sharp reader who has no project context.
- Order: state the main conclusion first, then the background, then how it works.
- Keep known technical terms. Define an unfamiliar term once in plain words.
- Read only `languages/<lang>/profile.md` and `languages/<lang>/banned-guide.md` in workflow step 2. Skip the outline.
- Return only the rewrite, with no preamble or commentary. The "Report" step still applies when you guessed something or the script did not run.

## Brief the AI needs

1. What the text is for, in 1 or 2 lines.
2. The facts it must hold, with exact numbers and names.
3. The reader and what they do after reading.
4. The person to write in (first, second or third), if it matters.
5. Words to use and words to avoid.

## Checklist

- [ ] The opening holds the main fact and takes at most 2 sentences.
- [ ] No recap and no closing summary.
- [ ] The text follows the person the brief asks for, or is about the subject when the brief names none.
- [ ] Every number, name and event is in the source.
- [ ] `python3 <skill-dir>/scripts/check_style.py text.md --lang <lang> --type common`
