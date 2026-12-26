---
name: agent-plain-writing-user-guide
description: "Write, rewrite or shorten a step-by-step guide for general, non-technical product users in plain, concrete Vietnamese (vi), English (en) or Japanese (ja). Use for a user manual, end-user how-to, help center or KB article, onboarding guide, FAQ, troubleshooting page, or when a user guide is too technical or wordy. Do not use for developer docs such as a README, install steps for engineers, a runbook, or an API spec (use agent-plain-writing-api-design), nor for pure translation, marketing copy, UI strings or code comments. Viết, viết lại, rút gọn hướng dẫn sử dụng, cách thao tác, trang trợ giúp, FAQ, xử lý lỗi cho người dùng phổ thông. 一般ユーザー向けマニュアル・操作ガイド・使い方手順書・ヘルプページ・トラブルシューティングの作成・書き直し・簡潔化。"
---

# User guide (manual)

Use for guides written for general users who are not technical.

## Overrides to the core rules

- Short sentences (see profile). Each step is one action.
- The steps under one heading stay within `steps` in `profile.json`. Split a longer procedure into parts, each under its own heading.
- Continue the step numbers across the parts of one procedure. When the first part ends at step 6, the next part starts at step 7. Start again at 1 only for a separate task.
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
4. **Steps** (numbered, within `steps` under each heading).
5. **If something goes wrong** (table).

## Review lens

When reviewing a `user-guide` draft before you finish, check:
- **Task title:** The title names what the user wants to do.
- **One action per step:** Each numbered step contains one action (verb + object + where to click) within the sentence limit.
- **Continuous step numbers:** When one procedure has several parts, each part continues the numbers of the part before it.
- **Exact bolded UI labels:** Button and menu names match the screen labels exactly and appear in bold.
- **No internal-mechanism leaks:** State only what the user sees and gets; drop backend internals and unreplaced jargon.
- **Troubleshooting table present:** End with an `If something goes wrong` table mapping what the user sees to what to do.
- **Checker clean:** `python3 <skill-dir>/scripts/check_style.py user-guide.md --lang <lang> --type user-guide` exits `0`.

## Brief the AI needs

1. The feature name and its purpose (1 or 2 lines).
2. The real steps, in order, with the exact button labels.
3. Who the user is and what they already know.
4. Common errors and the messages shown on screen.
5. Internal mechanism, **if any**: say which parts the user does not need. The AI will drop them.
