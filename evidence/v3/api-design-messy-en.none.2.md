# API design: Cancel booking

## Overview

This endpoint cancels a hotel booking. Staff can cancel any booking. **Guests can cancel only their own bookings.**

## Endpoint

```
POST /v1/bookings/{booking_id}/cancel
```

### Path parameter

| Name | Description |
|---|---|
| `booking_id` | ID of the booking to cancel |

### Request body

| Field | Type | Required | Constraints |
|---|---|---|---|
| `reason` | string | No | Maximum 200 characters |

Example:

```json
{
  "reason": "Change of travel plans"
}
```

## Permissions and rules

| Rule | Guest | Staff |
|---|---|---|
| Bookings the caller can cancel | Own bookings only | Any booking |
| Cancellation less than 24 hours before check-in | Rejected | Allowed |

## Responses

### Success

The API returns `200`, and the booking status becomes `cancelled`.

### Errors

| Status | Error code | Condition |
|---|---|---|
| `403` | `booking_forbidden` | A guest tries to cancel someone else's booking |
| `404` | `booking_not_found` | The booking ID is unknown |
| `409` | `booking_already_cancelled` | The booking is already cancelled |
| `422` | `cancel_too_late` | A guest tries to cancel less than 24 hours before check-in |

## Refund processing

After a successful cancellation, the API puts a refund job on the payment queue. The API does **not** wait for the refund, so a `200` response does not mean that the refund is complete.

The refund amount is not yet decided (owner: finance).

## Test scenarios

| # | Caller | Scenario | Expected result |
|---|---|---|---|
| 1 | Guest | Own booking, 24 hours or more before check-in | `200`, status `cancelled`, refund job queued |
| 2 | Guest | Own booking, less than 24 hours before check-in | `422 cancel_too_late` |
| 3 | Guest | Someone else's booking | `403 booking_forbidden` |
| 4 | Staff | Any guest's booking | `200`, status `cancelled`, refund job queued |
| 5 | Staff | Less than 24 hours before check-in | `200`, status `cancelled`, refund job queued |
| 6 | Guest or staff | Unknown booking ID | `404 booking_not_found` |
| 7 | Guest or staff | Booking already cancelled | `409 booking_already_cancelled` |
| 8 | Guest or staff | Valid cancellation without `reason` | `200` |
| 9 | Guest or staff | Valid cancellation with a `reason` of exactly 200 characters | `200` |

## Open questions

1. **Refund amount:** How much is refunded? Finance has not decided.
2. **Invalid `reason`:** What status and error code apply if `reason` exceeds 200 characters or is not a string?
3. **Error precedence:** Which error is returned when several apply, for example when a guest targets someone else's booking that is already cancelled?
4. **Check-in time:** Which check-in time and time zone are used for the 24-hour rule?
5. **Authentication:** How is the caller identified as a guest or staff, and what is returned to an unauthenticated caller?
6. **Response format:** What do the success and error response bodies contain?
7. **Queue failure:** What happens if the refund job cannot be put on the payment queue?
