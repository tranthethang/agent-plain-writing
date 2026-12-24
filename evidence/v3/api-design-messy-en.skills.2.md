## Identity

- Method and path: `POST /v1/bookings/{booking_id}/cancel`
- Purpose: cancel a booking.
- Callers: staff and guests.
- Staff may cancel any booking, including less than 24 hours before check-in.
- Guests may cancel only their own booking.
- Guests must not cancel less than 24 hours before check-in (check-in time and time zone: `TBD-1`).

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
| --- | --- | --- | --- | --- |
| `booking_id` | Request | string | Yes | Path parameter |
| `reason` | Request | string | No | Body field, at most 200 characters |
| Response body | Response | `TBD-2` | N/A | None |

## Endpoint

Request: `POST /v1/bookings/{booking_id}/cancel`

```json
{"reason": "Change of travel plans"}
```

Response, status 200: response body (`TBD-2`)

## Processing

- On success, the system sets the booking status to `cancelled`.
- After a successful cancellation, the system puts a refund job on the payment queue.
- The API must not wait for the refund before it responds.
- Refund amount: `TBD-3`.
- Execution order of checks and error precedence: `TBD-4`.

## Errors

| Condition | HTTP status | Error code |
| --- | --- | --- |
| No booking matches `booking_id` | 404 | `booking_not_found` |
| A guest tries to cancel another person's booking | 403 | `booking_forbidden` |
| The booking is already cancelled | 409 | `booking_already_cancelled` |
| A guest cancels less than 24 hours before check-in | 422 | `cancel_too_late` |
| `reason` is longer than 200 characters | `TBD-5` | `TBD-5` |

## Side effects

- Async job: one refund job on the payment queue after a successful cancellation.

## Open items

- `TBD-1`: which check-in time and time zone does the system use for the 24-hour limit?
- `TBD-2`: which fields does the success response body contain, and what are their types?
- `TBD-3`: how much is refunded? Finance has not decided.
- `TBD-4`: in which order does the system run the checks, and which error wins when several fail?
- `TBD-5`: which HTTP status and error code does the system return when `reason` is too long?
