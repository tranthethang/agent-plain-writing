## Identity

- Method and path: `POST /v1/bookings/{booking_id}/cancel`
- Purpose: cancel a booking.
- Callers: staff and guests.
- Staff may cancel any booking, including less than 24 hours before check-in.
- Guests may cancel only their own booking.
- Guests must not cancel less than 24 hours before check-in.

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
| --- | --- | --- | --- | --- |
| `booking_id` | Request | TBD-1 | Yes | Path parameter |
| `reason` | Request | string | No | At most 200 characters |
| Response body | Response | TBD-2 | N/A | None |

## Endpoint

Request:

```http
POST /v1/bookings/{booking_id}/cancel
Content-Type: application/json

{"reason": "string"}
```

Response, status 200: response body (TBD-2)

## Processing

- On success, the system must set the booking status to `cancelled`.
- Execution order and error precedence: TBD-3.

## Errors

| Condition | HTTP status | Error code |
| --- | --- | --- |
| No booking has the given `booking_id` | 404 | `booking_not_found` |
| A guest tries to cancel another person's booking | 403 | `booking_forbidden` |
| The booking is already cancelled | 409 | `booking_already_cancelled` |
| A guest cancels less than 24 hours before check-in | 422 | `cancel_too_late` |
| `reason` is longer than 200 characters | TBD-4 | TBD-4 |

## Side effects

- After a successful cancellation, the system puts a refund job on the payment queue.
- The API must not wait for the refund before it responds.
- Refund amount: TBD-5.

## Open items

- `TBD-1`: what is the type of `booking_id`?
- `TBD-2`: which fields does the success response body contain, and what are their types?
- `TBD-3`: in what order does the system run the checks, and which error wins when several apply?
- `TBD-4`: which HTTP status and error code does the system return when `reason` is longer than 200 characters?
- `TBD-5`: how much money does the system refund?
