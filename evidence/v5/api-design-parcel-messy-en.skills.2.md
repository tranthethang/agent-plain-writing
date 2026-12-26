## Overview

This endpoint changes the delivery slot of a parcel. The courier app calls it when a customer opens the parcel and picks another slot.

## Endpoint and request

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

| Field | In | Required | Rule |
| --- | --- | --- | --- |
| `parcel_id` | Path | Yes | The parcel to change |
| `slot_id` | Body | Yes | String. The app takes it from the slot list |

## Permissions and business rules

- Only customers call this endpoint. No other role calls it.
- A customer may change the slot only of their own parcel.
- The system must allow a change only when the parcel is `scheduled`.
- A customer may change the slot at most 2 times per parcel.
- The slot picked at checkout must not count as a change.
- A rejected request must not use up a change.
- The system must reject a slot that is full.

## Success response

Status 200. The system must save the new slot before it responds.

| Field | Rule |
| --- | --- |
| `parcel_id` | The changed parcel |
| `slot_start` | Start of the new slot, ISO 8601 with offset |
| `slot_end` | End of the new slot, ISO 8601 with offset |
| `changes_left` | Integer. Number of changes the customer still has for this parcel |

## Errors

| Condition | HTTP status | Error code |
| --- | --- | --- |
| The parcel does not exist | 404 | `parcel_not_found` |
| The parcel belongs to another customer | 404 | `parcel_not_found` |
| The parcel is `out_for_delivery` | 409 | `parcel_not_changeable` |
| The customer has already made 2 changes to this parcel | 409 | `change_limit_reached` |
| The chosen slot is full | 409 | `slot_full` |

Unknown parcels and other customers' parcels get the same response, so nobody can probe parcel IDs.

## Processing and side effects

The system runs no background work for this change. The new slot is already saved when the app receives the response.

## Test cases

| Case | Expected result |
| --- | --- |
| First change on a `scheduled` parcel, to a slot that is not full | 200 with the new slot, `changes_left` is one |
| Second change on the same parcel | 200, `changes_left` is zero |
| One change over the limit of 2 | 409 `change_limit_reached` |
| Parcel whose slot was picked at checkout, then changed for the first time | 200, `changes_left` is one |
| Rejected request with a full slot, then a first successful change | 409 `slot_full`, then 200 with `changes_left` as one |
| Parcel is `out_for_delivery` | 409 `parcel_not_changeable` |
| Chosen slot is full | 409 `slot_full` |
| Unknown `parcel_id` | 404 `parcel_not_found` |
| Another customer's parcel | 404 `parcel_not_found` |
| Check the stored slot right after a 200 response | The parcel has the new slot |

## Open questions

- When a delivery fails and is scheduled again, does the count of changes start over? Operations must decide this.
- Which status and error code does the system return for a parcel that is neither `scheduled` nor `out_for_delivery`?
- Which status and error code does the system return when `slot_id` is missing, is not a string, or matches no slot?
- What does the system return to a caller who is not a customer?
- When a request fails more than one check, which error does the system return?
- When a customer picks the slot the parcel already has, does the system accept it, and does it count as a change?
