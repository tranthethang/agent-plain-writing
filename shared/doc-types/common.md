---
name: agent-plain-writing-common
description: "Write, rewrite or shorten a short operational notice, announcement, release note, changelog, internal incident or status update, or deslopify an agent reply or short standalone snippet in plain Vietnamese (vi), English (en) or Japanese (ja). Use only when no specialized plain-writing type fits. Do not use for a tech blog or public postmortem (agent-plain-writing-tech-blog), personal essay (agent-plain-writing-essay), or end-user guide (agent-plain-writing-user-guide), nor for API endpoint specs, READMEs, runbooks, PR descriptions, pure translation, fiction, poetry, marketing copy, UI strings or code comments. Viết, viết lại, rút gọn thông báo, ghi chú phát hành, cập nhật sự cố nội bộ, tin nhắn vận hành, hoặc bỏ giọng AI cho câu trả lời ngắn. お知らせ・リリースノート・社内障害連絡・ステータス共有の作成や、短い回答のAIっぽい表現の書き直し。"
---

# Common

Use for any text that no other type fits: a short technical notice, an announcement, a release note, an internal message, or an unclear write/rewrite/shorten request. This type is the fallback.

If the request clearly matches a specialized type, hand off to that sub-skill instead:

| Request | Sub-skill |
|---|---|
| Technical experience post | `agent-plain-writing-tech-blog` |
| Personal, reflective essay | `agent-plain-writing-essay` |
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
- Replace a vague word with the exact condition, amount or speed. When the source does not give one, delete the word.
- Use one requirement word for each level through the whole text, such as "must" for every mandatory rule.
- Write a rule as the condition first, then the result.
- Add no fact, number, reaction or inner thought that the brief lacks.

## Structure

1. **Opening** (at most 2 sentences): the main fact.
2. **Content**: paragraphs within the `paragraph` limit in `profile.json`. Group related impact points (for example, downtime and connection impact) into one natural paragraph instead of splitting every fact into a single-sentence paragraph. Use a list when the items are parallel, and a table when they have the same fields.
3. **End**: stop when the content ends. Add a closing line only when the reader has one action to take.

No fixed headings. Add a heading only when the text is long enough that a reader needs to find a part.

## Review lens

When reviewing a `common` draft before you finish, check:
- **Direct opening:** State the main fact in at most 2 sentences with no greeting, recap, or context-setting.
- **No telegram-style staccato:** Group related facts into natural paragraphs instead of isolated one-sentence lines; cut mechanical transitions (`Therefore`, `In addition`, `Furthermore`).
- **Consistent person and grounded facts:** Follow the requested person (or write about the subject when none is named); every number, name, and event comes from the source.
- **Clean stop:** End when the content ends, with no closing summary or empty thanks.
- **Checker clean:** `python3 <skill-dir>/scripts/check_style.py text.md --lang <lang> --type common` exits `0`.

## Reply rewrite mode

Use this mode when the user asks to deslopify or rewrite an agent reply (or the text pasted after the request).

- Target reader: a sharp reader who has no project context.
- Order: state the main conclusion first, then the background, then how it works.
- Keep known technical terms. Define an unfamiliar term once in plain words.
- Run `check_style.py --rules` and read only `languages/<lang>/profile.md` in workflow step 2. Skip the outline.
- Return only the rewrite, with no preamble or commentary. The "Report" step still applies when you guessed something or the script did not run.

## Brief the AI needs

1. What the text is for, in 1 or 2 lines.
2. The facts it must hold, with exact numbers and names.
3. The reader and what they do after reading.
4. The person to write in (first, second or third), if it matters.
5. Words to use and words to avoid.
