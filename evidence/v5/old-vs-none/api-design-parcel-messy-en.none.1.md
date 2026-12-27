# API design: change a parcel's delivery slot

## Overview

A customer opens a parcel in the app and picks another delivery time slot. This endpoint saves that choice. Only customers call it; no other role does.

```
PATCH /v1/parcels/{parcel_id}/delivery-slot
```

## Request

| Field | In | Type | Required | Description |
|---|---|---|---|---|
| `parcel_id` | path | | yes | The parcel whose delivery slot is being changed |
| `slot_id` | body | string | yes | The new slot. The app gets this value from the slot list |

```json
{
  "slot_id": "<slot_id>"
}
```

## Rules

- **Ownership:** a customer can change the slot only for their own parcel.
- **Parcel status:** the slot can be changed only while the parcel is `scheduled`.
- **Change limit:** each parcel allows **2 changes**.
  - Picking the slot at checkout does not count as a change.
  - A rejected request does not use up a change.
- **Slot capacity:** a slot that is already full cannot be selected.

## Success response

The new slot is saved before the API responds. Nothing runs in the background.

`200 OK`

| Field | Type | Description |
|---|---|---|
| `parcel_id` | | The parcel that was changed |
| `slot_start` | ISO 8601 with offset | Start of the slot |
| `slot_end` | ISO 8601 with offset | End of the slot |
| `changes_left` | integer | Number of changes the customer still has for this parcel |

```json
{
  "parcel_id": "<parcel_id>",
  "slot_start": "<ISO 8601 date-time with offset>",
  "slot_end": "<ISO 8601 date-time with offset>",
  "changes_left": 1
}
```

## Errors

A rejected request does not use up a change.

| Status | Code | When |
|---|---|---|
| 404 | `parcel_not_found` | The parcel is unknown, or it belongs to another customer |
| 409 | `parcel_not_changeable` | The parcel is no longer `scheduled`, for example it is `out_for_delivery` |
| 409 | `change_limit_reached` | Both changes for this parcel have been used |
| 409 | `slot_full` | The selected slot is already full |

Another customer's parcel returns the same 404 as an unknown parcel, so that nobody can probe parcel IDs.

## Test cases

| Scenario | Expected result |
|---|---|
| First change on a `scheduled` parcel, slot has room | 200, `changes_left` is 1 |
| Second change on the same parcel | 200, `changes_left` is 0 |
| Third change on the same parcel | 409 `change_limit_reached` |
| First change after the slot was picked at checkout | 200, `changes_left` is 1 |
| Rejected request, followed by a valid first change | 200, `changes_left` is 1 |
| Parcel is `out_for_delivery` | 409 `parcel_not_changeable` |
| Selected slot is full | 409 `slot_full` |
| Unknown `parcel_id` | 404 `parcel_not_found` |
| Another customer's parcel | 404 `parcel_not_found` |

## Open questions

**Pending decision (owner: ops)**

- If a delivery fails and is scheduled again, does the change count start over?

**Not yet specified**

- What is returned when `slot_id` is missing, is not a string, or matches no slot?
- What is returned to an unauthenticated caller or a non-customer role?
- What is the format of the error response body?
- Which error takes precedence when a request fails more than one rule?
- Does selecting the parcel's current slot succeed, and does it use up a change?
