# Cancel Booking API

## Overview

This endpoint cancels a hotel booking. Staff can cancel any booking. **Guests can cancel only their own booking.**

## Endpoint

```
POST /v1/bookings/{booking_id}/cancel
```

| Parameter | In | Type | Required | Description |
|---|---|---|---|---|
| `booking_id` | path | not specified | Yes | The booking to cancel |
| `reason` | body | string, max 200 characters | No | Reason for the cancellation |

## Permissions and rules

| Rule | Guest | Staff |
|---|---|---|
| Cancel their own booking | Yes | Yes (staff can cancel any booking) |
| Cancel someone else's booking | No (`403 booking_forbidden`) | Yes |
| Cancel less than 24 hours before check-in | No (`422 cancel_too_late`) | Yes |

The 24-hour rule blocks a guest only when **less than** 24 hours remain before check-in.

## Success response

**Status:** `200`

The booking status becomes `cancelled`.

## Error responses

| Status | Code | Condition |
|---|---|---|
| `403` | `booking_forbidden` | A guest tries to cancel someone else's booking |
| `404` | `booking_not_found` | The `booking_id` is unknown |
| `409` | `booking_already_cancelled` | The booking is already cancelled |
| `422` | `cancel_too_late` | A guest tries to cancel less than 24 hours before check-in |

## Refund processing

After a successful cancellation, the service puts a refund job on the payment queue. The API does **not** wait for the refund, so a `200` response does not mean that the refund is complete.

The refund amount is undecided (pending finance).

## Test cases

| # | Caller and booking state | Expected result |
|---|---|---|
| 1 | Guest, own booking, more than 24 hours before check-in | `200`, status `cancelled`, refund job queued |
| 2 | Guest, someone else's booking | `403 booking_forbidden` |
| 3 | Guest, own booking, less than 24 hours before check-in | `422 cancel_too_late` |
| 4 | Staff, any guest's booking | `200`, status `cancelled`, refund job queued |
| 5 | Staff, less than 24 hours before check-in | `200`, status `cancelled`, refund job queued |
| 6 | Unknown `booking_id` | `404 booking_not_found` |
| 7 | Booking already cancelled | `409 booking_already_cancelled` |
| 8 | Successful cancellation without `reason` | `200` |
| 9 | Successful cancellation with a `reason` of 200 characters | `200` |
| 10 | Successful cancellation while the refund is still pending | `200` returned without waiting for the refund |

## Open questions

1. **Refund amount:** How much is refunded? Finance has not decided.
2. **Long `reason`:** What status and error code does a `reason` over 200 characters return?
3. **Authentication:** How is the caller identified as a guest or staff, and what is returned to an unauthenticated caller?
4. **Response formats:** What do the success and error response bodies contain?
5. **Check-in time:** Which time and time zone are used for the 24-hour rule?
6. **After check-in:** Can guests or staff cancel once the check-in time has passed?
7. **Error precedence:** Which error is returned when several conditions apply, such as a guest requesting someone else's cancelled booking?
8. **Queue failure:** What happens if the refund job cannot be put on the payment queue?
