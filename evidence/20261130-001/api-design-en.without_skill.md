## API Design Specification: Create a Post

### Endpoint

`POST /wp/v2/posts` creates a single post.

### Target Audience

Backend developers and QA engineers implementing and testing a blog API.

---

### Request Parameters & Fields

| Field        | Type / Values                                              | Requirement / Behavior                                                                                                   |
| ------------ | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `title`      | String (max length: `TBD`)                                 | Title of the post. Either `title` or `content` must be present.                                                          |
| `content`    | String                                                     | Body of the post. Either `title` or `content` must be present.                                                           |
| `status`     | One of: `publish`, `future`, `draft`, `pending`, `private` | Publication state of the post. Defaults to `draft`.                                                                      |
| `date`       | Date/time                                                  | Required to be later than the current time when `status` is `future`.                                                    |
| `slug`       | String                                                     | Unique URL part of the post. When missing, generated from `title`; a numeric suffix is added if the slug already exists. |
| `categories` | List of integers                                           | Category IDs. Each ID must exist.                                                                                        |

---

### Business Rules

- **Role authorization:** Only `editor` and `author` roles may create a post.

- **Content presence:** At least one of `title` or `content` must be present.

- **Publication state & permissions:** `status` defaults to `draft` and accepts `publish`, `future`, `draft`, `pending`, or `private`; only an `editor` may set `status` to `publish`.

- **Scheduled date validation:** When `status` is `future`, `date` must be later than the current time.

- **Slug generation:** When `slug` is omitted, it is built from `title`, and a numeric suffix is appended if the slug already exists.

- **Category validation:** Every integer ID in `categories` must exist.

- **Title length:** Maximum length of `title` is `TBD`.

---

### Responses & Error Codes

| HTTP Status | Error Code            | Condition                                                           |
| ----------- | --------------------- | ------------------------------------------------------------------- |
| `201`       | —                     | Post created successfully; returns the saved post.                  |
| `400`       | `rest_empty_post`     | Both `title` and `content` are missing.                             |
| `400`       | `rest_invalid_date`   | `status` is `future` and `date` is not later than the current time. |
| `400`       | `rest_invalid_term`   | One or more IDs in `categories` do not exist.                       |
| `403`       | `rest_cannot_create`  | Caller role is neither `editor` nor `author`.                       |
| `403`       | `rest_cannot_publish` | Caller has role `author` and sets `status` to `publish`.            |
