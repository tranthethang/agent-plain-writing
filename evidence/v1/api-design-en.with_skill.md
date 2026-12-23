## Identity

- Method and path: `POST /wp/v2/posts`
- Purpose: create one post.
- Authorization: only the roles `editor` and `author` may create a post. Only the role `editor` may set `status` to `publish`.

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
|---|---|---|---|---|
| `title` | Request | string | Conditional (`content` is missing) | at most `TBD-1` characters |
| `content` | Request | string | Conditional (`title` is missing) | None |
| `status` | Request | enum | No | `publish`, `future`, `draft`, `pending`, `private` |
| `date` | Request | `TBD-2` | Conditional (`status` is `future`) | Later than the current time |
| `slug` | Request | string | No | None |
| `categories` | Request | array of integers | No | Each id must exist |
| `(saved post)` | Response | `TBD-3` | None | None |

## Endpoint

Request:

```json
{
  "title": "Release notes",
  "content": "Details of the release.",
  "status": "draft",
  "slug": "release-notes",
  "categories": [1, 4]
}
```

Response, status 201:

```json
{
  "title": "Release notes",
  "content": "Details of the release.",
  "status": "draft",
  "slug": "release-notes",
  "categories": [1, 4]
}
```

## Processing

- Default: when `status` is missing, set `status` to `draft`.
- Generates: when `slug` is missing, build `slug` from `title`. When `title` is also missing, follow `TBD-4`.
- Generates: when `slug` already exists, add a numeric suffix.
- Execution order: `TBD-5`.
- Error precedence: `TBD-5`.

## Errors

| HTTP | Code | Condition |
|---|---|---|
| 403 | `rest_cannot_create` | Caller role is not `editor` or `author` |
| 403 | `rest_cannot_publish` | Caller role is `author` and `status` is `publish` |
| 400 | `rest_empty_post` | Both `title` and `content` are missing |
| `TBD-6` | `TBD-6` | `status` is not one of `publish`, `future`, `draft`, `pending`, `private` |
| 400 | `rest_invalid_date` | `status` is `future` and `date` is not later than the current time |
| 400 | `rest_invalid_term` | At least one id in `categories` does not exist |

## Side effects

None

## Open items

- `TBD-1`: What is the maximum length of `title`?
- `TBD-2`: What is the data type and format of `date`?
- `TBD-3`: Which fields belong to the saved post in the response?
- `TBD-4`: How does the system build `slug` when both `slug` and `title` are missing?
- `TBD-5`: What is the execution order and error precedence of the checks?
- `TBD-6`: Which HTTP status and code does the system return when `status` is not an allowed value?
