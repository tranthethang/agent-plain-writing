---
name: agent-plain-writing-user-guide
description: "Write, rewrite or shorten a step-by-step guide for general, non-technical product users in plain, concrete Vietnamese (vi), English (en) or Japanese (ja). Use for a user manual, end-user how-to, help center or KB article, onboarding guide, FAQ, troubleshooting page, or when a user guide is too technical or wordy. Do not use for developer docs such as a README, install steps for engineers, a runbook, or an API spec, nor for pure translation, marketing copy, UI strings or code comments. Viết, viết lại, rút gọn hướng dẫn sử dụng, cách thao tác, trang trợ giúp, FAQ, xử lý lỗi cho người dùng phổ thông. 一般ユーザー向けマニュアル・操作ガイド・使い方手順書・ヘルプページ・トラブルシューティングの作成・書き直し・簡潔化。"
---

# User guide (manual)

Use for guides written for general users who are not technical.

## Overrides to the core rules

- Short sentences (see profile).
- Jargon stays within `terms` in `profile.json`. Replace each term with an everyday word, or explain it in one sentence.
- Address the reader directly ("you" or the language's equivalent).

## Principles

1. **The title is the thing the user wants to do**: "Change your password", not "Password management feature".
2. **One action per step**: verb + object + where to click.
3. **One task is one unbroken numbered list.** Split only when the reader moves to a task that is complete on its own.
4. **State the result after important steps**: "You will see the message 'Saved'".
5. **Put no paragraph between steps.** State the consequence inside the step, after the action. When an action cannot be undone, start the step with the warning.
6. **Drop the internal mechanism.** Keep a reason that helps the reader do a step right or fix a problem.
7. **Use the exact words on the screen, in bold.** If the button says "Save", write **Save**, not "confirm and save".
8. **For each problem, give what the reader sees, the likely cause if the brief has one, and a fix complete enough to follow.** Give each problem its own small heading. Use a table only when every fix is one short action.
9. **Add no problem that the brief does not support or that cannot happen to this reader.**

## Structure of each guide

1. **Title**: the task.
2. **Goal** (one sentence): when to use it and what you get.
3. **Before you start** (if needed, at most 3 lines).
4. **Steps** (principles 2 to 5).
5. **If something goes wrong** (principles 8 and 9). Leave this part out when the brief gives no problem.

## Review lens

When reviewing a `user-guide` draft before you finish, check:
- **Task title:** The title names what the user wants to do.
- **One action per step:** Each numbered step contains one action (verb + object + where to click) within the sentence limit.
- **Unbroken list:** Each task is one numbered list, with no heading or paragraph between its steps.
- **Consequences in the step:** Each consequence follows its action. A warning about an action that cannot be undone comes first in its step.
- **Exact bolded UI labels:** Button and menu names match the screen labels exactly and appear in bold.
- **Useful reasons only:** Each reason helps the reader do a step right or fix a problem. No backend internals or unreplaced jargon are left.
- **Complete fixes:** Each problem comes from the brief. It has what the reader sees, the cause if the brief has one, and a fix the reader can follow.
- **Checker clean:** `python3 <skill-dir>/scripts/check_style.py user-guide.md --lang <lang> --type user-guide` exits `0`.

## Brief the AI needs

1. The feature name and its purpose (1 or 2 lines).
2. The real steps, in order, with the exact button labels.
3. Who the user is and what they already know.
4. Common errors: the message shown on screen, the likely cause if you know it, and the fix.
5. Internal mechanism, **if any**: say which parts help the user do a step or fix a problem. The AI will drop the rest.
