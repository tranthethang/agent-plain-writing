# Change the delivery slot

## Overview

A customer opens a parcel in the app and picks another time slot. The app calls this endpoint to save that slot.

## Endpoint and request

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

Path parameter: `parcel_id` identifies the parcel.

| Body field | Type | Required | Rule |
| --- | --- | --- | --- |
| `slot_id` | string | Yes | The app gets the value from the slot list |

## Permissions and business rules

- Only customers may call this endpoint.
- When the parcel belongs to another customer, the system must answer as for an unknown parcel. This stops callers from probing parcel IDs.
- The system must change the slot only when the parcel is `scheduled`.
- A customer may change the slot at most 2 times per parcel.
- Picking the slot at checkout must not count as a change.
- A rejected request must not use up a change.

## Success response

Status 200. The system must save the new slot before it responds. Nothing runs in the background.

| Field | Rule |
| --- | --- |
| `parcel_id` | The parcel that the customer changed |
| `slot_start` | Start of the slot, ISO 8601 with the offset |
| `slot_end` | End of the slot, ISO 8601 with the offset |
| `changes_left` | Integer. The number of changes the customer still has for this parcel |

## Errors

| Condition | HTTP status | Error code |
| --- | --- | --- |
| The parcel is unknown | 404 | `parcel_not_found` |
| The parcel belongs to another customer | 404 | `parcel_not_found` |
| The parcel is `out_for_delivery` | 409 | `parcel_not_changeable` |
| The customer has already made 2 changes to this parcel | 409 | `change_limit_reached` |
| The chosen slot is full | 409 | `slot_full` |
| `slot_id` is missing or is not a string | TBD-1 | TBD-1 |
| `slot_id` matches no slot | TBD-2 | TBD-2 |
| The caller is not a customer | TBD-3 | TBD-3 |

## Test cases

| Case | Expected result |
| --- | --- |
| A customer makes the first change to their `scheduled` parcel and picks a slot that is not full | 200 with `parcel_id`, `slot_start`, `slot_end`; `changes_left` is one |
| The same customer makes the second change to that parcel | 200; `changes_left` is zero |
| The same customer tries a third change to that parcel | 409 `change_limit_reached` |
| The customer picked a slot at checkout, then makes the first change | 200; `changes_left` is one |
| A request is rejected with `slot_full`, then the customer makes the first successful change | 200; `changes_left` is one |
| Check `slot_start` and `slot_end` in a success response | Both are ISO 8601 with the offset |
| Read the parcel's slot right after a 200 response | The new slot is saved |
| The parcel ID is unknown | 404 `parcel_not_found` |
| The parcel belongs to another customer | 404 `parcel_not_found` |
| The parcel is `out_for_delivery` | 409 `parcel_not_changeable` |
| The chosen slot is full | 409 `slot_full` |

## Open questions

- TBD-1: Which HTTP status and error code does the system return when `slot_id` is missing or is not a string?
- TBD-2: Which HTTP status and error code does the system return when `slot_id` matches no slot?
- TBD-3: Which HTTP status and error code does the system return when the caller is not a customer?
- Which error does the system return when the parcel is neither `scheduled` nor `out_for_delivery`?
- When a request fails more than one check, which error does the system return?
- When a delivery fails and is scheduled again, does the change count start over? Ops has to decide this.
