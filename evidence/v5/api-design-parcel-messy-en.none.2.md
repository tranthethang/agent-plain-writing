# API design: change a parcel's delivery slot

A customer opens a parcel in the app and picks another time slot. This endpoint saves that choice.

## Endpoint

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

Only customers call this endpoint. No other role does.

## Request

| Field | In | Type | Required | Description |
|---|---|---|---|---|
| `parcel_id` | path | | yes | The parcel to change |
| `slot_id` | body | string | yes | The new slot. The app gets this value from the slot list. |

## Rules

- A customer can change the delivery slot of their own parcels only.
- The parcel must be `scheduled`. Once it is `out_for_delivery`, the slot can't be changed.
- Each parcel allows **2 changes**.
- Picking the slot at checkout does not count as a change.
- A rejected request does not use up a change.

## Success response

Status: `200`

The new slot is saved before the API responds. Nothing runs in the background.

| Field | Type | Description |
|---|---|---|
| `parcel_id` | | The parcel that was changed |
| `slot_start` | string, ISO 8601 with offset | Start of the slot |
| `slot_end` | string, ISO 8601 with offset | End of the slot |
| `changes_left` | integer | Number of changes the customer still has for this parcel |

## Errors

| Status | Code | When | What QA should check |
|---|---|---|---|
| `404` | `parcel_not_found` | The parcel does not exist, or it belongs to another customer | Both cases return the same response, so nobody can probe for valid IDs |
| `409` | `change_limit_reached` | The parcel has already had 2 changes | A third change is rejected |
| `409` | `parcel_not_changeable` | The parcel is `out_for_delivery` | The slot stays unchanged and no change is used up |
| `409` | `slot_full` | The requested slot is already full | The slot stays unchanged and no change is used up |

## Open question

**Does the change count start over when a failed delivery is scheduled again?** Operations has to decide this. Until then, the behavior is undefined.

## Not yet specified

These points need an answer before they can be fully implemented or tested:

- The response when `slot_id` is missing, is not a string, or does not match any slot.
- The response when the caller is not authenticated or is not a customer.
- The error code for a parcel that is neither `scheduled` nor `out_for_delivery`.
- Which error is returned when a request breaks more than one rule, such as a full slot on a parcel with no changes left.
