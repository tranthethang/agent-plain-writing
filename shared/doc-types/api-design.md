---
name: agent-plain-writing-api-design
description: "Write, rewrite, shorten or deslopify the design spec of one API endpoint for developers and QA in plain, concrete Vietnamese (vi), English (en) or Japanese (ja). Use for a REST or HTTP endpoint spec, API contract, endpoint docs, request and response DTO fields, status codes and error table, or when an existing endpoint spec is vague or wordy. Do not use to choose an API architecture, compare REST with GraphQL, set API standards, implement an endpoint or generate an OpenAPI file. Do not use for pure translation, marketing copy, UI strings or code comments. Viết, viết lại, rút gọn, bỏ giọng AI cho tài liệu thiết kế API, đặc tả API, mô tả endpoint, request/response, bảng lỗi. API設計書・エンドポイント仕様書・リクエスト/レスポンス・エラー定義の作成・書き直し・簡潔化。"
---

# API design

Use when you write the design of one API endpoint: purpose, fields, processing and errors. Reader: developers and QA.

## Overrides to the core rules

- Sentence limit is tighter than in `tech-blog` (see profile).
- Jargon is allowed without limit, but **one concept gets one name**.
- No long prose. Use tables, bullets and numbered steps.
- **Use the fixed template below.** Do not add sections, do not remove sections, do not reorder them.

## Principles

1. **`TBD-n` discipline.** Write `TBD-n` (for example `TBD-1`, never bare `TBD`) inline only for a gap the brief names, a conflict between brief rules, a brief rule missing its input, a stated constraint with no error code, or a missing fact that blocks implementation. Omit non-blocking or inferable items and untouched cases. Every inline `TBD-n` maps 1-to-1 to one unique spec question in `Open items` (no duplicate questions, no example requests, no questions the brief already answers).
2. **One owner for each fact.** `Identity` owns every role rule (including role rules on field values). `DTO` owns input limits only. `Endpoint` owns the success status. `Processing` owns generated values, defaults, execution order, and error precedence. `Errors` owns all validation and role checks (condition, HTTP status, code). Never repeat an owned fact in another section.
3. **Never guess a number, field type, required flag, or component.** A field type is known when given by the brief, the glossary (including text descriptions such as title, body, name, or URL part -> `string`), an enum of allowed strings (write `enum` consistently for fixed value sets), or integer IDs in the glossary. Never guess unstated types such as `datetime`. Write known types directly with no `TBD-n`; mark unknown blocking gaps `TBD-n` and omit non-blocking ones.
4. **Name the actor.** "The system checks...", "The client sends...". Avoid passive voice.
5. **Use requirement words consistently** (RFC 2119 style; exact words per language in `profile.md`): `must` (mandatory), `must not` (forbidden), `should` (recommended), `may` (optional).
6. **Condition -> result:** write "When <condition>, the system must <action>."
7. **Every error has three parts:** condition, HTTP status, and error code. Mark an open code `TBD-n`. Write no sentence that only points to `Errors`.
8. **No vague words:** avoid words that leave a condition, amount, or speed open (enforced by `check_style.py --rules` / `banned-guide.md`).
9. **One concept, one name.** Pick "order" and never mix in "purchase" or "request".
10. **No pointer to another API.** State the rule here instead of "same as other endpoints".

## Template

Write these 7 sections in this exact order as `##` headings (localized titles from `api_sections` in `profile.json` or `check_style.py --scaffold`):

1. **Identity.** Method, path, purpose, and every role rule. Add caller and idempotency only when stated or blocking.
2. **DTO and field mapping.** One table with columns `Field, Direction, Type, Required, Constraint` in that order, including response fields as rows (an unknown response is one row with type `TBD-n`). Use `profile.md` labels for `Direction`, `Required`, and `None` for empty cells; never leave a cell blank. Response fields always returned use the profile's required label (`Yes` / `必須` / `Có`), while an unknown-schema placeholder row (`TBD-n`) uses the profile's N/A label (`N/A` / `該当なし` / `Không áp dụng`), never `—`.
3. **Endpoint.** One request example and one success response example with status, containing no `TBD-n` and only fields with known types. Omit an example if no field type is known. When the response schema is `TBD-n`, state only the HTTP status (for example `Response, status 201: saved post (TBD-3)`) and never echo the request JSON as a response example.
4. **Processing.** Number steps only when the brief gives execution order; otherwise use unnumbered bullets and mark execution order or error precedence `TBD-n`. When both execution order and error precedence point to the same `TBD-n`, merge them into one line. Vary phrasing by action type (`Default:`, `Generates:`, `Execution order:`, `Error precedence:`) instead of repeating `"The system must..."`. Give each rule with an edge case its own step. Skip the Mermaid diagram when execution order is `TBD-n` or fewer than 3 meaningful nodes exist; otherwise add one fenced Mermaid sequence diagram or flowchart using only actors and components named in the brief.
5. **Errors.** One table with condition, HTTP status, and error code.
6. **Side effects.** Audit, events, cache, async jobs. If read-only or none are stated, write exactly `None` (the `profile.md` label) with no surrounding prose. Never repeat the main action.
7. **Open items.** One spec question per `TBD-n` (HTTP status and code of one error row count as one question).

Exclude tech stack, project conventions, error contracts, changelogs, and test links.

## Review lens

When reviewing an `api-design` draft before you finish, check:
- **Fixed template order:** All 7 sections appear in template order with no added sections and no empty table cells.
- **No `TBD-n` inflation:** Every `TBD-n` is a real blocking gap or conflict from the brief (no bare `TBD`, no known types or inferable defaults, no `TBD-n` in examples) and maps 1-to-1 to one unique spec question in `Open items`.
- **No leaked checks:** Role rules live in `Identity` only and validation/role checks live in `Errors` only (condition, HTTP status, code); `Processing` lists none of them.
- **Single owner per fact:** Input limits live in `DTO` only (`Field, Direction, Type, Required, Constraint` with response rows), success status in `Endpoint` only (when the response schema is `TBD-n`, state only the HTTP status and never echo the request JSON as a response example), and defaults/generated values/order/precedence in `Processing` only.
- **No `"The system must..."` boilerplate:** `Processing` varies phrasing by action type, numbers steps only when order is given, merges `Execution order` and `Error precedence` into one line when both share a `TBD-n`, and skips Mermaid when order is `TBD-n` or fewer than 3 meaningful nodes exist.
- **Clean `Side effects` and terms:** `Side effects` is exactly `None` when read-only or none exist; `Required` labels follow `profile.md` (`Yes` / `必須` / `Có` for always-returned Response fields, `N/A` / `該当なし` / `Không áp dụng` for unknown-schema `TBD-n` placeholder rows, never `—`); zero vague words and one name per concept.
- **Checker clean:** `python3 <skill-dir>/scripts/check_style.py spec.md --lang <lang> --type api-design` exits `0`.

## Brief the AI needs

1. The idea of the API: purpose, who calls it, when.
2. Business rules already decided.
3. One fully filled API as a model.
4. The glossary of agreed terms (if any).

If item 1 or 2 is missing, ask. Do not infer business rules.
