# Cancel Booking API Design

## Overview

This document specifies the endpoint that cancels a hotel booking. Staff can cancel any booking. Guests can cancel only their own.

## Endpoint

```
POST /v1/bookings/{booking_id}/cancel
```

| Parameter | In | Type | Required | Description |
|---|---|---|---|---|
| `booking_id` | path | Not specified | Yes | The booking to cancel |
| `reason` | body | string, max 200 characters | No | Reason for the cancellation |

Example request body:

```json
{
  "reason": "Change of plans"
}
```

## Authorization and Time Limit

| Caller | Bookings they can cancel | Less than 24 hours before check-in |
|---|---|---|
| Guest | Only their own | Rejected with `422 cancel_too_late` |
| Staff | Any | Allowed |

A guest who tries to cancel someone else's booking receives `403 booking_forbidden`.

## Success Response

The API returns `200`, and the booking status becomes `cancelled`.

## Refund Processing

After a successful cancellation, the API puts a refund job on the payment queue. The API does not wait for the refund, so a `200` response does not mean the refund has completed.

The refund amount has not been decided by finance.

## Errors

| Status | Code | Condition |
|---|---|---|
| `403` | `booking_forbidden` | A guest tries to cancel someone else's booking |
| `404` | `booking_not_found` | The booking ID is unknown |
| `409` | `booking_already_cancelled` | The booking is already cancelled |
| `422` | `cancel_too_late` | A guest tries to cancel less than 24 hours before check-in |

## Test Scenarios

| # | Caller | Setup | Expected result |
|---|---|---|---|
| 1 | Guest | Own booking, more than 24 hours before check-in | `200`, status `cancelled`, refund job queued |
| 2 | Guest | Own booking, less than 24 hours before check-in | `422 cancel_too_late` |
| 3 | Guest | Someone else's booking | `403 booking_forbidden` |
| 4 | Staff | Any guest's booking, more than 24 hours before check-in | `200`, status `cancelled`, refund job queued |
| 5 | Staff | Booking less than 24 hours before check-in | `200`, status `cancelled`, refund job queued |
| 6 | Staff | Unknown booking ID | `404 booking_not_found` |
| 7 | Staff | Already cancelled booking | `409 booking_already_cancelled` |

## Open Questions

- **Refund amount:** How much is refunded? Finance has not decided.
- **Exactly 24 hours:** The rule rejects guest cancellations "less than 24 hours before check-in", so exactly 24 hours should be allowed. QA should confirm this boundary and which time zone and check-in time it is measured against.
- **Invalid `reason`:** What status and error code are returned when `reason` exceeds 200 characters or is not a string?
- **Authentication:** How is the caller identified as guest or staff, and what is returned to an unauthenticated request?
- **Error precedence:** Which error applies when several conditions are true, for example when a guest targets another guest's cancelled booking?
- **Response body:** What does the `200` response, and each error response, contain?
- **Queue failure:** What happens if the refund job cannot be put on the payment queue?
