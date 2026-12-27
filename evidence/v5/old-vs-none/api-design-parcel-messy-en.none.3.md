# API design: change a parcel's delivery slot

A customer opens a parcel in the app and picks another time slot. This endpoint saves that change.

## Endpoint

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

**Caller:** the customer only. No other role calls this endpoint.

## Request

| Field | In | Type | Required | Description |
|---|---|---|---|---|
| `parcel_id` | path | not specified | yes | The parcel to change |
| `slot_id` | body | string | yes | The new slot. The app gets this value from the slot list. |

```json
{
  "slot_id": "<slot_id from the slot list>"
}
```

## Rules

- The parcel must be `scheduled`.
- A customer can change the slot at most **2 times per parcel**.
- Picking the slot at checkout does not count as a change.
- A rejected request does not use up a change.
- The new slot is saved before the API responds. Nothing runs in the background.

## Success response: `200`

| Field | Type | Description |
|---|---|---|
| `parcel_id` | not specified | The parcel that was changed |
| `slot_start` | string, ISO 8601 with offset | Start of the new slot |
| `slot_end` | string, ISO 8601 with offset | End of the new slot |
| `changes_left` | integer | Number of changes the customer still has for this parcel |

```json
{
  "parcel_id": "<parcel_id>",
  "slot_start": "<ISO 8601 date-time with offset>",
  "slot_end": "<ISO 8601 date-time with offset>",
  "changes_left": 1
}
```

The example shows the response to the first successful change on a parcel.

## Errors

| Status | Code | When |
|---|---|---|
| `404` | `parcel_not_found` | The parcel does not exist, or it belongs to someone else |
| `409` | `parcel_not_changeable` | The parcel is not `scheduled`, for example it is `out_for_delivery` |
| `409` | `change_limit_reached` | The parcel has already had 2 changes |
| `409` | `slot_full` | The requested slot is full |

Unknown parcels and other customers' parcels return the same `404`, so that nobody can probe for parcel IDs.

## Test cases

| Scenario | Expected result |
|---|---|
| First change on a `scheduled` parcel, slot has room | `200`, `changes_left` is `1` |
| Second change on the same parcel | `200`, `changes_left` is `0` |
| Third change on the same parcel | `409 change_limit_reached` |
| First change on a parcel whose slot was picked at checkout | `200`, `changes_left` is `1` |
| Rejected request, followed by a valid one | The rejected request does not reduce `changes_left` |
| Parcel is `out_for_delivery` | `409 parcel_not_changeable` |
| Requested slot is full | `409 slot_full` |
| Unknown `parcel_id` | `404 parcel_not_found` |
| Another customer's parcel | `404 parcel_not_found` |

## Open question

| Question | Who decides |
|---|---|
| If a delivery fails and is scheduled again, does the change count start over? | Ops |

## Not yet specified

These points affect implementation and testing and still need a definition:

- The response when `slot_id` is missing, is not a string, or does not match any slot.
- The response when the caller is not authenticated or is not a customer.
- The format of the error response body.
- Which error is returned when more than one `409` condition applies.
