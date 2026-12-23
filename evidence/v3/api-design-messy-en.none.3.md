# Cancel Booking API Design

## Overview

This endpoint cancels a hotel booking. Guests can cancel only their own bookings. Staff can cancel any booking.

## Endpoint

`POST /v1/bookings/{booking_id}/cancel`

| Parameter | In | Type | Required | Description |
|---|---|---|---|---|
| `booking_id` | path | not specified | yes | The booking to cancel |
| `reason` | body | string, max 200 characters | no | Reason for the cancellation |

Example request body (illustrative value):

```json
{
  "reason": "Change of travel plans"
}
```

## Authorization and Rules

| Caller | Which bookings | Less than 24 hours before check-in |
|---|---|---|
| Guest | **Own bookings only** | Cannot cancel (`422 cancel_too_late`) |
| Staff | Any booking | Can cancel |

A guest who tries to cancel someone else's booking receives `403 booking_forbidden`.

## Success Response

The API returns `200`, and the booking status becomes `cancelled`.

## Refund Processing

After a successful cancellation, the API puts a refund job on the payment queue. The API does not wait for the refund, so a `200` response does not mean that the refund has been completed.

## Errors

| Status | Code | Condition |
|---|---|---|
| `403` | `booking_forbidden` | A guest tries to cancel another person's booking |
| `404` | `booking_not_found` | The `booking_id` is unknown |
| `409` | `booking_already_cancelled` | The booking is already cancelled |
| `422` | `cancel_too_late` | A guest tries to cancel less than 24 hours before check-in |

## Test Scenarios

| # | Scenario | Expected result |
|---|---|---|
| 1 | Guest cancels own booking 24 hours or more before check-in | `200`, status `cancelled`, refund job queued |
| 2 | Guest cancels own booking less than 24 hours before check-in | `422 cancel_too_late` |
| 3 | Guest cancels another person's booking | `403 booking_forbidden` |
| 4 | Staff cancels a guest's booking | `200`, status `cancelled`, refund job queued |
| 5 | Staff cancels less than 24 hours before check-in | `200`, status `cancelled`, refund job queued |
| 6 | Unknown `booking_id` | `404 booking_not_found` |
| 7 | Booking is already cancelled | `409 booking_already_cancelled` |
| 8 | Successful cancellation without `reason` | `200`, status `cancelled` |
| 9 | Successful cancellation while the refund is still pending | `200` is returned without waiting for the refund |

## Open Questions

- **Refund amount:** How much is refunded? Finance has not decided.
- **Invalid `reason`:** What status and error code apply when `reason` exceeds 200 characters or is not a string?
- **Multiple error conditions:** Which error takes precedence? For example, a guest may try to cancel another person's booking that is already cancelled.
- **Time zone:** Which time zone and check-in time are used to calculate the 24-hour limit?
