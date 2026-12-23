# API Design Document: Create a Post

## Endpoint Overview

- **Method**: `POST`
- **Path**: `/wp/v2/posts`
- **Description**: Creates one post.
- **Source**: WordPress REST API reference for posts, endpoint "Create a Post".

## Roles and Permissions

- **Allowed Roles**: `editor`, `author`
- **Unauthorized Roles**: Any role other than `editor` or `author` receives HTTP 403 (`rest_cannot_create`).

## Fields

- **`title`**: The title of the post. Either `title` or `content` must be present. Maximum length: `TBD`.
- **`content`**: The body of the post. Either `title` or `content` must be present.
- **`status`**: The publication state of the post.
  - Allowed values: `publish`, `future`, `draft`, `pending`, `private`.
  - Default value: `draft`.
- **`slug`**: The unique URL part of the post.
- **`categories`**: List of category ids (integers).
- **`date`**: Used when `status` is set to `future`.

## Business Rules and Logic

1. **Content Requirement**:
   - At least one of `title` or `content` must be present.
   - If both `title` and `content` are missing, the API returns HTTP 400 (`rest_empty_post`).

2. **Status and Publishing Permissions**:
   - `status` defaults to `draft` if not specified.
   - Only the `editor` role may set `status` to `publish`.
   - If an `author` role submits a request with `status` set to `publish`, the API returns HTTP 403 (`rest_cannot_publish`).

3. **Scheduled Posts (`future` status)**:
   - When `status` is `future`, `date` must be later than the current time.
   - If `date` is not later than the current time when `status` is `future`, the API returns HTTP 400 (`rest_invalid_date`).

4. **Slug Generation and Uniqueness**:
   - If `slug` is missing, the system generates it from `title`.
   - If the resulting or provided slug already exists, the system appends a numeric suffix to ensure uniqueness.

5. **Category Validation**:
   - Each ID supplied in `categories` must exist.
   - If an unknown ID is provided, the API returns HTTP 400 (`rest_invalid_term`).

## Responses

### Success

- **HTTP 201 Created**: Returned on successful creation along with the saved post.

### Errors

- **HTTP 400 Bad Request**:
  - `rest_empty_post`: Both `title` and `content` are missing.
  - `rest_invalid_date`: `status` is set to `future`, but `date` is not later than the current time.
  - `rest_invalid_term`: An ID in `categories` does not exist.
- **HTTP 403 Forbidden**:
  - `rest_cannot_create`: The user does not have the `editor` or `author` role.
  - `rest_cannot_publish`: An `author` attempts to set `status` to `publish`.
