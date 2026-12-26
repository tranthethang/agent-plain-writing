# English examples: API design

Stories and numbers in these examples are illustrations, not facts.

Requirement words in this document: **must**, **must not**, **should**, **may**. One word per level.

## Bad → good pairs

### 1. Vague performance

**Bad:** The API returns results quickly.
**Good:** The API must respond within 500 ms at P95.
(If no figure is known, ask under the open questions: "What is the P95 target for this API?")

### 2. Vague error handling

**Bad:** The system handles out-of-stock errors appropriately.
**Good:** When an item is out of stock, the system returns 409 with the code `OUT_OF_STOCK` and does not create the order.

### 3. Vague authorization

**Bad:** Only users with appropriate permissions can perform this action.
**Good:** Only the roles `admin` and `staff` may call this API. Any other role receives 403.

### 4. Vague security

**Bad:** Data is stored securely.
**Good:** Passwords are stored as bcrypt hashes. The system must not store a plain-text password.

### 5. A process written as prose

**Bad:** First the system checks whether the cart is empty, and if it is not, it then proceeds to check the stock of each item, and if stock is sufficient, it creates the order and subsequently clears the cart.
**Good:**
1. The system checks that the cart is not empty.
2. The system checks stock for each line.
3. The system creates the order with status `PENDING`.
4. The system clears the cart.

### 6. Vague retry

**Bad:** If necessary, the system retries.
**Good:** When a call to the payment service fails, the system retries up to 3 times, 2 seconds apart. After the third failure, it returns 503.
(If the source gives no figure, ask: "How many times does the system retry, and how far apart?")

### 7. Input written as prose

**Bad:** The API accepts the necessary information such as the cart ID, the payment method and an optional note.
**Good:**

| Field | Required | Rule |
|---|---|---|
| `cart_id` | Yes | The cart must belong to the caller |
| `payment_method` | Yes | `card` or `cod` |
| `note` | No | At most 200 characters |

### 8. "etc."

**Bad:** Order status can be PENDING, PAID, etc.
**Good:** Order status is one of `PENDING`, `PAID`, `SHIPPED`, `CANCELLED`. If the source is incomplete, ask: "What is the full list of statuses?"

### 9. Inconsistent terms

**Bad:** When a user creates an order, the system saves the purchase request into the orders table.
**Good:** When a user creates an order, the system saves the order into the `orders` table.
**Convention:** "order" in prose, `orders` as the table name. Never "purchase" or "request" for the same thing.

### 10. Writing a condition

**Bad:** In the event that the user has not logged in, access shall be denied.
**Good:** When the request has no valid token, the system must return 401.

### 11. A rule with no test case

(The brief says: `note` has at most 200 characters, and a longer note returns 422 `NOTE_TOO_LONG`.)

**Bad:** The error table lists 422 `NOTE_TOO_LONG`. The spec has no test case for it.
**Good:** Test cases: "`note` has exactly 200 characters: 201" and "`note` is one character over the limit: 422 `NOTE_TOO_LONG`".
**Fault:** QA must work out the cases from the rules, and can miss the limit itself.
**Fix:** Give each limit two cases: the limit, and the nearest value that breaks it.

### 12. A test case with no rule behind it

(The brief does not say what happens when two callers reserve the same slot at the same time.)

**Bad:** Test case: "Two callers reserve one slot at the same time: the first gets 201 and the second gets 409."
**Good:** Open question: "When two callers reserve one slot at the same time, which one gets it?"
**Fault:** The test states a rule that nobody decided.
**Fix:** Turn an undecided result into an open question.

### 13. "Same as siblings"

**Bad:** Errors: same as the other room endpoints.
**Good:** List every error of this endpoint in its own table. When only the code of a known error is missing, put `TBD-1` in its cell and add `- TBD-1: <question>`.
**Fault:** The reader cannot check the endpoint alone.
**Fix:** Write the rule here, or ask an open question.

### 14. Two checks that fail together

**Bad:** The system checks the overlap, the opening hours and the quota when it creates a reservation.
**Good:** The system checks opening hours, then overlap, then the daily quota. When two checks fail, the first one in this order decides the error.
**Fault:** The reader cannot tell which error wins when two checks fail.
**Fix:** Write the order and the error that wins. When the source gives no order, ask: "Which error does the system return when two checks fail?"

### 15. An empty-list case with no rule

**Bad:** The API returns the reservations of a room.
**Good:** The API returns the reservations of a room. When the room has none, it returns 200 with `items` as an empty array.
**Fault:** QA cannot tell 200 from 404 for an empty result.
**Fix:** Give the empty case its own sentence with a status.

### 16. Processing with steps and a diagram

**Bad:** A diagram alone, with no numbered steps. Or steps alone, for a flow with three branches.
**Good:** Numbered steps first, then one Mermaid block that shows the same order:

````markdown
1. The system generates `reservation_id`.
2. The system computes `ends_at` from `starts_at` and `minutes`.
3. The system saves the reservation with status `CONFIRMED`.

```mermaid
sequenceDiagram
    Client->>API: POST /v1/reservations
    API->>API: generate id and compute end
    API->>DB: save reservation
    API-->>Client: response
```
````

**Fault:** The diagram holds behavior that the steps do not state.
**Fix:** The steps own the rules. The diagram shows the order only.

### 17. A type that nobody gave

(The brief gives the path `/v1/rooms/{room_id}` and no type for `room_id`.)

**Bad:** `room_id` (string, in the path): the room to read.
**Good:** `room_id` (in the path): the room to read.
**Fault:** A place in the URL is not a type. The ID can be an integer or a uuid.
**Fix:** Write a type only when the source gives it.

### 18. A question that the rule already answers

(The brief says: `date` must be a date in the future, and a missing `date` has no error code.)

**Bad:** Must the date be in the future?
**Good:** Which HTTP status and code does the system return when `date` is missing?
**Fault:** The question repeats a stated rule and skips the decision that is still open.
**Fix:** Ask for the missing decision, here the error for a missing `date`.

### 19. A mark that the reader must look up

**Bad:** After the system saves a reservation, it sends `TBD-2` to the owner within `TBD-3`.
**Good:** After the system saves a reservation, it tells the owner. Open question: "How does the system tell the owner, and how soon?"
**Fault:** The reader must jump to a list to understand the sentence.
**Fix:** State what is known, and ask the rest in plain words. Keep `TBD-1` for a table cell that blocks implementation.

### 20. A speed rule with no number

(The brief says the API responds quickly and gives no time limit.)

**Bad:** The API must respond within 500 ms at P95.
**Good:** Open question: "What is the time limit for a response?"
**Fault:** The number 500 ms is not in the source.
**Fix:** Ask for the limit. Do not write a number.

## Complete filled API (reference shape)

````markdown
## Overview

Creates a reservation for one meeting room. The booking web app calls this endpoint.

## Endpoint and request

`POST /v1/reservations`

| Field | Type | Required | Rule |
|---|---|---|---|
| `room_id` | uuid | Yes | The room to reserve |
| `starts_at` | datetime | Yes | The start must be in the future |
| `minutes` | integer | Yes | 30 to 240, in steps of 30 |
| `note` | string | No | At most 200 characters |

```json
{"room_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7", "starts_at": "2026-12-01T09:00:00Z", "minutes": 60}
```

## Permissions and business rules

- Only the roles `admin` and `staff` may create a reservation.
- The slot must lie inside opening hours.
- Two reservations of one room must not overlap.

## Success response

Status 201. The reservation has the status `CONFIRMED`.

```json
{"reservation_id": "rv-88", "status": "CONFIRMED", "ends_at": "2026-12-01T10:00:00Z"}
```

## Errors

| Condition | HTTP status | Error code |
|---|---|---|
| `minutes` breaks its rule | 400 | `INVALID_MINUTES` |
| The slot lies outside opening hours | 400 | `OUTSIDE_HOURS` |
| The start is in the past | 400 | `TBD-1` |
| The caller has another role | 403 | `FORBIDDEN` |
| Another reservation overlaps the slot | 409 | `ROOM_TAKEN` |

The system checks opening hours before overlap. When both checks fail, it returns `OUTSIDE_HOURS`.

## Processing and side effects

The system writes one audit record for each saved reservation.

## Test cases

| Case | Expected result |
|---|---|
| `staff` reserves a free slot for 30 minutes | 201, status `CONFIRMED` |
| `admin` reserves a free slot for 240 minutes | 201, status `CONFIRMED` |
| `minutes` is one step above 240 | 400 `INVALID_MINUTES` |
| `minutes` is one step below 30 | 400 `INVALID_MINUTES` |
| `note` has exactly 200 characters | 201 |
| The caller has a role other than `admin` and `staff` | 403 `FORBIDDEN` |
| The slot overlaps another reservation | 409 `ROOM_TAKEN` |
| The slot is outside opening hours and overlaps another reservation | 400 `OUTSIDE_HOURS` |

## Open questions

- `TBD-1`: which error code does the system return when the start is in the past?
- Which status and code does the system return when `note` is over 200 characters?
- May a reservation start at the exact minute when another one ends?
- How many days ahead may a caller reserve?
````

## Your own samples

<!-- Paste one API you filled in well. The AI learns from this more than from any description. -->
