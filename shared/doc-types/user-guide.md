---
name: agent-plain-writing-user-guide
description: "Write, rewrite or shorten a step-by-step user guide or manual for general, non-technical readers in plain concrete language with countable limits, in Vietnamese (vi), English (en) or Japanese (ja). Use for a how-to, a manual, setup steps or a help page, or when a guide is too technical. Do not use for pure translation, marketing copy, UI strings or code comments. Viết, viết lại, rút gọn hướng dẫn sử dụng tiếng Việt, Anh, Nhật. マニュアル・手順書の作成・書き直し・簡潔化。"
---

# User guide (manual)

Use for guides written for general users who are not technical.

## Overrides to the core rules

- Short sentences (see profile). Each step is one action.
- At most 7 steps per procedure.
- Jargon stays within `terms` in `profile.json`. Replace each term with an everyday word, or explain it in one sentence.
- Address the reader directly ("you" or the language's equivalent).
- Button and menu names use the exact label on the screen, in bold.

## Principles

1. **The title is the thing the user wants to do**: "Change your password", not "Password management feature".
2. **One action per step**: verb + object + where to click.
3. **State the result after important steps**: "You will see the message 'Saved'".
4. **Say what the user gets. Drop the internal mechanism.** Never explain how the system works inside.
5. **Use the exact words on the screen.** If the button says "Save", write **Save**, not "confirm and save".
6. **Warnings take one line**, placed right before the risky step.
7. **End with "If something goes wrong"**, as a table: what you see → what to do.

## Structure of each guide

1. **Title**: the task.
2. **Goal** (one sentence): when to use it and what you get.
3. **Before you start** (if needed, at most 3 lines).
4. **Steps** (numbered, at most 7).
5. **If something goes wrong** (table).

## Review lens

When reviewing a `user-guide` draft before you finish, check:
- **No internal-mechanism leaks:** Does the guide state only what the user sees and gets, dropping backend or system internals?
- **One action per step:** Does each numbered step contain a single action (verb + object + where to click)?
- **Exact bolded UI labels:** Do button and menu names match the screen labels exactly and appear in bold?
- **Troubleshooting table present:** Does the guide end with an `If something goes wrong` table mapping what the user sees to what to do?

## Brief the AI needs

1. The feature name and its purpose (1 or 2 lines).
2. The real steps, in order, with the exact button labels.
3. Who the user is and what they already know.
4. Common errors and the messages shown on screen.
5. Internal mechanism, **if any**: say which parts the user does not need. The AI will drop them.

## Checklist

- [ ] The title is a task.
- [ ] One action per step, within the sentence limit.
- [ ] Button names match the screen, in bold.
- [ ] No internal mechanism and no unreplaced jargon.
- [ ] There is an "If something goes wrong" section.
- [ ] `python3 <skill-dir>/scripts/check_style.py user-guide.md --lang <lang> --type user-guide`
