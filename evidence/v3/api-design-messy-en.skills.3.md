## Identity

- Method and path: `POST /v1/bookings/{booking_id}/cancel`
- Purpose: cancel a booking.
- Callers: staff and guests.
- Staff may cancel any booking, including less than 24 hours before check-in.
- Guests may cancel only their own booking.
- Guests must not cancel less than 24 hours before check-in.

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
|---|---|---|---|---|
| `reason` | Request | string | No | At most 200 characters |
| `TBD-1` | Response | `TBD-1` | N/A | None |

## Endpoint

Request:

```json
{"reason": "string"}
```

Response, status 200: response body `TBD-1`.

## Processing

- Status change: the system must set the booking status to `cancelled`.
- Execution order and error precedence: `TBD-2`.

## Errors

| Condition | HTTP status | Error code |
|---|---|---|
| No booking has the given `booking_id` | 404 | `booking_not_found` |
| A guest tries to cancel another person's booking | 403 | `booking_forbidden` |
| The booking is already cancelled | 409 | `booking_already_cancelled` |
| A guest cancels less than 24 hours before check-in | 422 | `cancel_too_late` |
| `reason` is longer than 200 characters | `TBD-3` | `TBD-3` |

## Side effects

- After a successful cancellation, the system must put a refund job on the payment queue.
- The API must not wait for the refund before it responds.
- Refund amount: `TBD-4`.

## Open items

- `TBD-1`: which fields, with which types, does the success response body contain?
- `TBD-2`: in what order does the system run the checks, and which error wins when several apply?
- `TBD-3`: which HTTP status and error code does the system return when `reason` is too long?
- `TBD-4`: how much is refunded? Finance has not decided.

<!-- report -->
I left out the loyalty points screen update and the general "cancellation experience" remark, since neither is a rule for this endpoint. I also gave no type for `booking_id` because the chat doesn't state one.
