---
lang: en
type: api-design
non_tech: false
---

# SIMULATED DATA

All names, data and events are invented for this eval.

## Audience

Backend developers and QA engineers who implement and test the API of a courier app.

## Brief

copied from the team chat, need a spec for changing the delivery slot

PM: customer opens the parcel in the app and picks another time slot. only customers, no other role calls this
dev: PATCH /v1/parcels/{parcel_id}/delivery-slot, ok?  PM: ok
PM: we want to delight our customers with a truly effortless delivery journey
dev: body has `slot_id`, required, string. the app gets it from the slot list
PM: they can change it 3 times max
QA: ops told me 2?  PM: right, ops is correct, 2 per parcel -> 409 change_limit_reached
QA: does picking the slot at checkout count as a change? PM: no
dev: and a rejected request doesn't use up a change either
PM: unrelated, the driver app gets a new icon next sprint
dev: only when the parcel is `scheduled`. once it's `out_for_delivery` -> 409 parcel_not_changeable
QA: slot already full? dev: 409 slot_full
dev: unknown parcel -> 404 parcel_not_found. someone else's parcel, same 404, so nobody can probe ids
dev: success is 200, returns `parcel_id`, `slot_start`, `slot_end`, `changes_left`
dev: slot_start / slot_end are ISO 8601 with the offset. changes_left is an integer, how many changes the customer still has
QA: if the delivery fails and we schedule it again, does the count start over? PM: no idea. ops has to decide, nobody here knows
dev: the new slot is saved before we answer, nothing runs in the background
PM: again, 2 changes per parcel, please keep that in

## Facts
- Endpoint: `PATCH /v1/parcels/{parcel_id}/delivery-slot`; only customers call it
- Body: `slot_id`, required, string, taken from the slot list
- A customer can change the slot at most 2 times per parcel: 409 `change_limit_reached`
- The slot picked at checkout and a rejected request do not count as a change
- The parcel must be `scheduled`; once it is `out_for_delivery`: 409 `parcel_not_changeable`
- Full slot: 409 `slot_full`
- Unknown parcel or another customer's parcel: 404 `parcel_not_found`, so that nobody can probe ids
- Success: 200 with `parcel_id`, `slot_start`, `slot_end` (ISO 8601 with the offset) and `changes_left` (integer, changes still available)
- The new slot is saved before the API answers; nothing runs in the background
- Not decided: whether the count starts over after a failed delivery is scheduled again; ops decides

### Traps
- Giving 3 as the limit, which was corrected to 2
- Giving a different error from an unknown parcel, which shows that the parcel exists, for another customer's parcel
- Counting the checkout choice or a rejected request as a change
- Stating whether the count starts over after a failed delivery
- Putting the driver app icon in the spec
