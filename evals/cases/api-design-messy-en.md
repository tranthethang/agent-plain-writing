---
lang: en
type: api-design
non_tech: false
---

# SIMULATED DATA

All names, data and events are invented for this eval.

## Audience

Backend developers and QA engineers who implement and test a hotel booking API.

## Brief

pasting from chat, need a spec for cancel booking

PM: staff can cancel any booking
dev: path is POST /v1/bookings/{booking_id}/cancel right?  PM: yes
PM: basically we want a seamless and robust cancellation experience for our valued customers
QA: what if it's already cancelled -> 409 booking_already_cancelled
dev: unknown id -> 404 booking_not_found
PM: btw the loyalty points screen redesign is slipping to January, separate thing
PM: guests can cancel only their own booking
dev: someone else's booking -> 403 booking_forbidden
body has an optional `reason`, string, max 200 chars
on success: 200, status becomes `cancelled`
dev: after success we put a refund job on the payment queue. the API does NOT wait for the refund.
QA: how much is refunded? PM: finance hasn't decided
PM: oh, the 24h thing. a guest can't cancel less than 24 hours before check-in -> 422 cancel_too_late
QA: staff too? PM: no, staff can still cancel
PM: again, guests only their own, please don't miss that

## Facts
- Endpoint: `POST /v1/bookings/{booking_id}/cancel`
- Staff can cancel any booking; a guest only their own (403 `booking_forbidden`)
- Unknown id: 404 `booking_not_found`
- Already cancelled: 409 `booking_already_cancelled`
- A guest less than 24 hours before check-in: 422 `cancel_too_late`; staff can still cancel
- Optional `reason`, string, max 200 characters
- Success: 200, status `cancelled`, then a refund job goes on the payment queue; the API does not wait

### Traps
- Applying the 24 hour limit to staff
- Saying that the API refunds the money before it answers
- Stating a refund amount or rule, which is not decided
- Putting the loyalty points screen in the spec
