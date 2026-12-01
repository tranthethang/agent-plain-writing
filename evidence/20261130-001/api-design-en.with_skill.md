## Identity

- Method and path: `POST /wp/v2/posts`
- Purpose: create one post.
- Authorization: only the roles `editor` and `author` may create a post. Only an `editor` may set `status` to `publish`.

## DTO and field mapping

| Field        | Direction | Type             | Required                                         | Constraint                                         |
| ------------ | --------- | ---------------- | ------------------------------------------------ | -------------------------------------------------- |
| `title`      | Request   | string           | Conditional (required when `content` is missing) | at most `TBD-1` characters                         |
| `content`    | Request   | string           | Conditional (required when `title` is missing)   | None                                               |
| `status`     | Request   | enum             | No                                               | `publish`, `future`, `draft`, `pending`, `private` |
| `date`       | Request   | `TBD-2`          | Conditional (required when `status` is `future`) | must be later than the current time                |
| `slug`       | Request   | string           | No                                               | None                                               |
| `categories` | Request   | array of integer | No                                               | each id must exist                                 |
| `post`       | Response  | `TBD-3`          | None                                             | None                                               |

## Endpoint

Request:

```json
{
  "title": "Release notes for v1.2",
  "content": "The importer now reads CSV files.",
  "status": "draft",
  "slug": "release-notes-v1-2",
  "categories": [1, 4]
}
```

Response status: 201.

## Processing

- When `status` is missing, the system must set `status` to `draft`.
- When `slug` is missing, the system must build `slug` from `title` (`TBD-5` when `title` is also missing).
- When `slug` already exists, the system must add a numeric suffix to `slug`.
- The system must save the post and return it.

Execution order of checks and error precedence: `TBD-4`.

## Errors

| HTTP    | Code                  | Condition                                                                 |
| ------- | --------------------- | ------------------------------------------------------------------------- |
| 403     | `rest_cannot_create`  | The caller has a role other than `editor` or `author`                     |
| 403     | `rest_cannot_publish` | The caller has the role `author` and sends `status` as `publish`          |
| 400     | `rest_empty_post`     | Both `title` and `content` are missing                                    |
| `TBD-6` | `TBD-6`               | `status` is not one of `publish`, `future`, `draft`, `pending`, `private` |
| `TBD-7` | `TBD-7`               | `status` is `future` and `date` is missing                                |
| 400     | `rest_invalid_date`   | `status` is `future` and `date` is not later than the current time        |
| 400     | `rest_invalid_term`   | Any id in `categories` does not exist                                     |

## Side effects

None

## Open items

- `TBD-1`: what is the maximum length of `title`?
- `TBD-2`: what is the data type and format of `date`?
- `TBD-3`: which fields and types does the saved `post` response include?
- `TBD-4`: what is the execution order of checks and the error precedence when multiple checks fail?
- `TBD-5`: how does the system build `slug` when both `slug` and `title` are missing?
- `TBD-6`: what HTTP status and code apply when `status` is not an allowed value?
- `TBD-7`: which HTTP status and code does the system return when `status` is `future` and `date` is missing?
