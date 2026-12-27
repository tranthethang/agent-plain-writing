## Overview

This endpoint cancels a hotel booking. Guests and staff call it.

## Endpoint and request

`POST /v1/bookings/{booking_id}/cancel`

| Field | Location | Required | Rule |
| --- | --- | --- | --- |
| `booking_id` | Path | Yes | The booking to cancel |
| `reason` | Body | No | String, at most 200 characters |

## Permissions and business rules

| Caller | Which bookings | Less than 24 hours before check-in |
| --- | --- | --- |
| Guest | Only their own | The system must not cancel the booking |
| Staff | Any booking | The system may cancel the booking |

The system must not cancel a booking that is already cancelled.

## Success response

The system returns status 200, and the booking status becomes `cancelled`.

## Errors

| Condition | HTTP status | Error code |
| --- | --- | --- |
| No booking has this `booking_id` | 404 | `booking_not_found` |
| A guest tries to cancel another person's booking | 403 | `booking_forbidden` |
| The booking is already cancelled | 409 | `booking_already_cancelled` |
| A guest cancels their own booking less than 24 hours before check-in | 422 | `cancel_too_late` |
| `reason` is longer than 200 characters | TBD-1 | TBD-2 |

## Processing and side effects

After a successful cancellation, the system must put a refund job on the payment queue. The API must not wait for the refund before it responds.

## Test cases

| Case | Expected result |
| --- | --- |
| A guest cancels their own booking more than 24 hours before check-in, without `reason` | 200, status `cancelled`, refund job on the payment queue |
| A guest cancels their own booking exactly 24 hours before check-in | 200, status `cancelled` |
| A guest cancels their own booking just under 24 hours before check-in | 422 `cancel_too_late` |
| Staff cancel a guest's booking more than 24 hours before check-in | 200, status `cancelled`, refund job on the payment queue |
| Staff cancel a booking less than 24 hours before check-in | 200, status `cancelled`, refund job on the payment queue |
| A guest tries to cancel another guest's booking | 403 `booking_forbidden` |
| The `booking_id` is unknown | 404 `booking_not_found` |
| The booking is already cancelled | 409 `booking_already_cancelled` |
| `reason` has exactly 200 characters | 200, status `cancelled` |
| The refund has not finished | The API still returns 200 |

## Open questions

- TBD-1: Which HTTP status does the system return when `reason` is longer than 200 characters?
- TBD-2: Which error code does the system return in that case?
- How much money does the system refund? Finance has not decided.
- When a request fails more than one check, which error does the system return? For example, a guest targets another person's booking that is already cancelled.
- Which time and time zone define check-in for the 24-hour rule?
- What does the success response body contain?
- What must the system do when it cannot put the refund job on the queue after a cancellation?
