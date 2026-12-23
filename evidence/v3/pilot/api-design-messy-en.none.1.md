# Cancel Booking API Design

## Overview

This document specifies the endpoint that cancels a hotel booking. Staff can cancel any booking. Guests can cancel **only their own** booking.

## Endpoint

```
POST /v1/bookings/{booking_id}/cancel
```

| Parameter | In | Type | Required | Description |
|---|---|---|---|---|
| `booking_id` | path | | Yes | The booking to cancel |
| `reason` | body | string | No | Maximum 200 characters |

Example request body:

```json
{
  "reason": "Change of travel plans"
}
```

## Authorization and Time Limit

| Caller | Which bookings | Less than 24 hours before check-in |
|---|---|---|
| Guest | Only their own | Rejected with `422 cancel_too_late` |
| Staff | Any | Allowed |

A guest who tries to cancel someone else's booking receives `403 booking_forbidden`.

## Success Response

The API returns `200`, and the booking status becomes `cancelled`.

## Refund Processing

After a successful cancellation, the API puts a refund job on the payment queue. The API **does not wait** for the refund, so a `200` response does not mean that the refund has been completed.

The refund amount is not yet decided (see [Open Questions](#open-questions)).

## Errors

| Status | Code | Condition |
|---|---|---|
| `403` | `booking_forbidden` | A guest tries to cancel someone else's booking |
| `404` | `booking_not_found` | The `booking_id` is unknown |
| `409` | `booking_already_cancelled` | The booking is already cancelled |
| `422` | `cancel_too_late` | A guest tries to cancel less than 24 hours before check-in |

## Test Scenarios

| # | Scenario | Expected result |
|---|---|---|
| 1 | Guest cancels their own booking 24 hours or more before check-in | `200`, status `cancelled`, refund job queued |
| 2 | Guest cancels their own booking less than 24 hours before check-in | `422 cancel_too_late` |
| 3 | Guest cancels someone else's booking | `403 booking_forbidden` |
| 4 | Staff cancels any guest's booking | `200`, status `cancelled`, refund job queued |
| 5 | Staff cancels a booking less than 24 hours before check-in | `200`, status `cancelled`, refund job queued |
| 6 | Caller cancels a booking that is already cancelled | `409 booking_already_cancelled` |
| 7 | Caller uses an unknown `booking_id` | `404 booking_not_found` |
| 8 | Request has no `reason` and otherwise qualifies | `200` |
| 9 | Request has a `reason` of exactly 200 characters and otherwise qualifies | `200` |

## Open Questions

| Question | Owner |
|---|---|
| How much is refunded? | Finance |
| What status and error code does the API return when `reason` is longer than 200 characters? | Not assigned |
