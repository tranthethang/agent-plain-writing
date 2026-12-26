## Overview

This endpoint changes the delivery slot of a parcel. A customer opens the parcel in the app and picks another time slot. Only customers call it.

## Endpoint and request

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

| Parameter | Location | Required | Rule |
|---|---|---|---|
| `parcel_id` | Path | Yes | The parcel to change |
| `slot_id` | Body | Yes | String. The app gets it from the slot list |

## Permissions and business rules

- A customer may change the slot only of their own parcel.
- The system must allow a change only when the parcel is `scheduled`.
- A customer may change the slot at most 2 times per parcel.
- Picking the slot at checkout must not count as a change.
- A rejected request must not use up a change.

## Success response

Status 200. The system must save the new slot before it responds.

| Field | Rule |
|---|---|
| `parcel_id` | The changed parcel |
| `slot_start` | Start of the slot, ISO 8601 with the offset |
| `slot_end` | End of the slot, ISO 8601 with the offset |
| `changes_left` | Integer. How many changes the customer still has for this parcel |

## Errors

| Condition | HTTP status | Error code |
|---|---|---|
| The parcel does not exist | 404 | `parcel_not_found` |
| The parcel belongs to someone else | 404 | `parcel_not_found` |
| The parcel is `out_for_delivery` | 409 | `parcel_not_changeable` |
| The customer has already made 2 changes to this parcel | 409 | `change_limit_reached` |
| The selected slot is full | 409 | `slot_full` |

The system must give the same 404 response for an unknown parcel and for someone else's parcel. This stops callers from probing parcel IDs.

## Processing and side effects

The system saves the new slot before it responds. No part of the change runs in the background.

## Test cases

| Case | Expected result |
|---|---|
| A customer makes the first change on their own `scheduled` parcel, to a slot that is not full | 200 with `parcel_id`, `slot_start`, `slot_end`; `changes_left` is one below the limit of 2 |
| The same customer makes the second change | 200; `changes_left` shows no changes left |
| The same customer tries one change over the limit | 409 `change_limit_reached` |
| A customer picked the slot at checkout, then makes the first change | 200; `changes_left` is one below the limit of 2 |
| A request is rejected with `slot_full`, then the customer makes the first successful change | 200; `changes_left` is one below the limit of 2 |
| The selected slot is full | 409 `slot_full` |
| The parcel is `out_for_delivery` | 409 `parcel_not_changeable` |
| The parcel does not exist | 404 `parcel_not_found` |
| The parcel belongs to another customer | 404 `parcel_not_found` |
| A change succeeds | The new slot is saved before the response; `slot_start` and `slot_end` carry an offset |

## Open questions

- Ops to decide: when a delivery fails and is scheduled again, does the change count start over?
- Which status and error code does the system return for a parcel that is neither `scheduled` nor `out_for_delivery`?
- Which status and error code does the system return when `slot_id` is missing or is not a string?
- Which status and error code does the system return when `slot_id` matches no slot?
- When a customer picks the slot the parcel already has, does the system accept it, and does it use up a change?
- When a request breaks more than one rule, which error does the system return? One example is a full slot after the limit is reached.
- Which status and error code does the system return when a caller is not a customer?
