## Identity

- Method and path: `POST /wp/v2/posts`
- Purpose: create one post.
- Authorization: only the roles `editor` and `author` may call this endpoint. Only an `editor` may set `status` to `publish`.

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
|---|---|---|---|---|
| `title` | Request | string | Conditional (when `content` is missing) | Maximum length: `TBD-1` |
| `content` | Request | string | Conditional (when `title` is missing) | None |
| `status` | Request | enum | No | `publish`, `future`, `draft`, `pending`, `private` |
| `date` | Request | `TBD-2` | Conditional (when `status` is `future`) | Must be later than the current time |
| `slug` | Request | string | No | None |
| `categories` | Request | integer[] | No | Each id must exist |
| `post` | Response | `TBD-3` | N/A | None |

## Endpoint

Request:

```json
{"title": "Hello world", "content": "Post body.", "status": "draft", "slug": "hello-world", "categories": [1, 2]}
```

Response, status 201: saved post (`TBD-3`).

## Processing

- Default: when `status` is missing, the system sets `status` to `draft`.
- Generates: when `slug` is missing, the system builds `slug` from `title` (`TBD-5`). When the `slug` already exists, the system adds a numeric suffix.
- Saves: the system stores the post.
- Execution order and error precedence: `TBD-4`.

## Errors

| HTTP | Code | Condition |
|---|---|---|
| 400 | `rest_empty_post` | Both `title` and `content` are missing |
| 400 | `rest_invalid_date` | `status` is `future` and `date` is not later than the current time |
| 400 | `rest_invalid_term` | An id in `categories` does not exist |
| 403 | `rest_cannot_create` | The caller has a role other than `editor` or `author` |
| 403 | `rest_cannot_publish` | An `author` sets `status` to `publish` |
| `TBD-6` | `TBD-6` | `status` is not one of `publish`, `future`, `draft`, `pending`, `private` |

## Side effects

None

## Open items

- `TBD-1`: what is the maximum length of `title`?
- `TBD-2`: what data type and format does `date` use, and which time zone applies?
- `TBD-3`: which fields does the saved post object return in the 201 response?
- `TBD-4`: what is the execution order of checks and the error precedence when two checks fail?
- `TBD-5`: how does the system build `slug` when both `title` and `slug` are missing?
- `TBD-6`: which HTTP status and error code apply when `status` is invalid?
