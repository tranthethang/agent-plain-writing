## Identity

- Method and path: `POST /v1/bookings/{booking_id}/cancel`
- Purpose: cancel a booking.
- Authorization:
  - Staff may cancel any booking, including less than 24 hours before check-in.
  - Guests may cancel only their own booking.
  - A guest must not cancel less than 24 hours before check-in.

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
|---|---|---|---|---|
| `booking_id` | Request | string | Yes | Path parameter |
| `reason` | Request | string | No | At most 200 characters |
| `TBD-1` | Response | `TBD-1` | N/A | None |

## Endpoint

Request:

```http
POST /v1/bookings/{booking_id}/cancel
Content-Type: application/json

{"reason": "Change of plans"}
```

Response, status 200: response body (`TBD-1`)

## Processing

- On success, the system sets the booking status to `cancelled`.
- After success, the system puts a refund job on the payment queue.
- The system responds without waiting for the refund.
- Execution order of the checks and error precedence: `TBD-2`.

## Errors

| Condition | HTTP status | Error code |
|---|---|---|
| No booking matches `booking_id` | 404 | `booking_not_found` |
| A guest tries to cancel another person's booking | 403 | `booking_forbidden` |
| The booking is already cancelled | 409 | `booking_already_cancelled` |
| A guest cancels less than 24 hours before check-in | 422 | `cancel_too_late` |
| `reason` is longer than 200 characters | `TBD-3` | `TBD-3` |

## Side effects

- Async job: one refund job on the payment queue. Refund amount: `TBD-4`.

## Open items

- `TBD-1`: which fields, with which types, does the success response body contain?
- `TBD-2`: in what order does the system run the checks, and which error wins when several fail?
- `TBD-3`: which HTTP status and error code does the system return when `reason` is longer than 200 characters?
- `TBD-4`: how much is refunded? Finance has not decided.
