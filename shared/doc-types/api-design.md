---
name: agent-plain-writing-api-design
description: "Write, rewrite, shorten or deslopify the design spec of one API endpoint for developers and QA in plain, concrete Vietnamese (vi), English (en) or Japanese (ja). Use for a REST or HTTP endpoint spec, API contract, endpoint docs, request and response DTO fields, status codes and error table, or when an existing endpoint spec is vague or wordy. Do not use to choose an API architecture, compare REST with GraphQL, set API standards, implement an endpoint or generate an OpenAPI file. Do not use for pure translation, marketing copy, UI strings or code comments. Viết, viết lại, rút gọn, bỏ giọng AI cho tài liệu thiết kế API, đặc tả API, mô tả endpoint, request/response, bảng lỗi. API設計書・エンドポイント仕様書・リクエスト/レスポンス・エラー定義の作成・書き直し・簡潔化。"
---

# API design

Use when you write the design of one API endpoint: purpose, request, rules, response, errors and test cases. Reader: developers and QA.

## Overrides to the core rules

- Sentence limit is tighter than in `tech-blog` (see profile).
- Jargon is allowed without limit, but **one concept gets one name**.
- No long prose. Use tables, bullets and numbered steps.
- Write a gap as an open question in plain words. The rule on `TBD-n` below replaces every other `TBD-n` rule in this skill.

## Principles

1. **Never guess.** Add no number, limit, field, status, error code, role or component that the brief does not give.
2. **Write a type only when the brief or the glossary gives it.** A name, a description or a place in the URL is not a type. When no type is known, leave out the `Type` column. When only some are known, put them in the `Rule` column.
3. **Name the actor.** "The system checks...", "The client sends...". Avoid passive voice.
4. **Use requirement words consistently** (RFC 2119 style; exact words per language in `profile.md`): `must` (mandatory), `must not` (forbidden), `should` (recommended), `may` (optional).
5. **Condition -> result:** write "When <condition>, the system must <action>."
6. **No vague words:** avoid words that leave a condition, amount, or speed open (enforced by `check_style.py --rules` / `banned-guide.md`).
7. **One concept, one name.** Pick "order" and never mix in "purchase" or "request".
8. **No pointer to another API.** State the rule here instead of "same as other endpoints".
9. **Say each rule in full once.** Another section may use the rule, such as an error row or a test case, but it must not change it.

## Sections

This list is guidance, not a fixed template. Rename, merge, drop or add a section when the content needs it. Localized titles are in `api_sections` in `profile.json` and in `check_style.py --scaffold`.

1. **Overview.** What the endpoint does and who calls it. Always cover this.
2. **Endpoint and request.** Method, path, path parameters and body fields, with the limits of each field. Always cover this.
3. **Permissions and business rules.** Include it when the brief gives rules. Use a table when two or more roles have different rules.
4. **Success response.** Status, returned fields and state change. Always cover this. When the brief gives no body, write the status and ask about the body under the open questions.
5. **Errors.** One table with condition, HTTP status and error code. Always cover this.
6. **Processing and side effects.** Include it when the brief gives an order, a queue, an event, a cache or an audit record. Number the steps only when the brief gives their order. Say what the response does not wait for.
7. **Test cases.** Always cover this. See the rules below.
8. **Open questions.** Include it when a gap remains.

Leave out a section that has nothing to say. Do not write "None" under its heading.

An example request or response is optional. Use only fields that the brief names. Add a Mermaid diagram only when it shows a flow of 3 or more actors or steps from the brief.

Leave out the tech stack, project conventions and side topics from the brief.

## Test cases

- Take every case from a rule in the brief. Give the setup or input, and the expected status with its error code or result.
- Cover the success case, each error, and each role that has its own rule.
- For each limit, test the limit itself and the nearest value that breaks it. Write the second one in words, such as "one character over the limit", because `--source` flags a number that the brief does not hold.
- Do not number the cases, for the same reason.
- When the brief does not settle what happens at a boundary or in a conflict, do not write a test for it. Write an open question.

## Open questions

- Write each question in plain words, so that the reader understands it without another section.
- Ask only about a gap that the brief names, a conflict between its rules, or a missing fact that blocks implementation or a test.
- Do not ask what the brief already answers. Do not ask the same question twice.
- Use `TBD-n` (`TBD-1`, never bare `TBD`) only in a table cell whose missing value blocks implementation. Give each one a question here: `- TBD-1: <question>`.

## Review lens

When reviewing an `api-design` draft before you finish, check:
- **Reader's needs:** The spec covers the purpose, the endpoint and request, the success response, the errors and the test cases. Every other section has content from the brief.
- **No guesses:** Every type, limit, status, error code and role comes from the brief or the glossary.
- **Rules kept whole:** Each rule keeps its actor, its condition and its exceptions, also in the error table and the test cases.
- **Tests from rules:** Each test case has an expected result that the brief supports. Each limit has a case on both sides.
- **Plain open questions:** Each gap is a question that makes sense on its own. `TBD-n` appears only in a table cell that blocks implementation.
- **Clean terms:** zero vague words and one name per concept.
- **Checker clean:** `python3 <skill-dir>/scripts/check_style.py spec.md --lang <lang> --type api-design` exits `0`.

## Brief the AI needs

1. The idea of the API: purpose, who calls it, when.
2. Business rules already decided.
3. One fully filled API as a model.
4. The glossary of agreed terms (if any).

If item 1 or 2 is missing, ask. Do not infer business rules.
