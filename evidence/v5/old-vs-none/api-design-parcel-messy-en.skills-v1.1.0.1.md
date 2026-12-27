## Identity

- Method and path: `PATCH /v1/parcels/{parcel_id}/delivery-slot`
- Purpose: change the delivery slot of a parcel. The customer opens the parcel in the app and picks another time slot.
- Caller: the courier app, on behalf of a customer.
- Authorization: only a customer may call this endpoint, and only for their own parcel.

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
|---|---|---|---|---|
| `parcel_id` | Request | string | Yes | Path parameter |
| `slot_id` | Request | string | Yes | Body field. The app takes it from the slot list |
| `parcel_id` | Response | string | Yes | None |
| `slot_start` | Response | string | Yes | ISO 8601 with offset |
| `slot_end` | Response | string | Yes | ISO 8601 with offset |
| `changes_left` | Response | integer | Yes | None |

## Endpoint

Request: `PATCH /v1/parcels/{parcel_id}/delivery-slot`

```json
{"slot_id": "<slot_id>"}
```

Response, status 200:

```json
{
  "parcel_id": "<parcel_id>",
  "slot_start": "<ISO 8601 with offset>",
  "slot_end": "<ISO 8601 with offset>",
  "changes_left": 1
}
```

## Processing

- Save: the system saves the new slot before it sends the response. No part of the change runs in the background.
- Change count: each successful change through this endpoint uses one of the parcel's 2 changes.
- Not counted: the slot picked at checkout and any rejected request.
- Generates: `changes_left` is the number of changes the customer still has for the parcel.
- Reschedule after a failed delivery: whether the change count starts over is TBD-1.
- Execution order and error precedence: TBD-2.

## Errors

| Condition | HTTP status | Error code |
|---|---|---|
| The parcel does not exist | 404 | `parcel_not_found` |
| The parcel belongs to another customer (same response as an unknown parcel, so nobody can probe ids) | 404 | `parcel_not_found` |
| The parcel status is not `scheduled`, for example `out_for_delivery` | 409 | `parcel_not_changeable` |
| The parcel has already used its 2 changes | 409 | `change_limit_reached` |
| The selected slot is full | 409 | `slot_full` |
| The caller is not a customer | TBD-3 | TBD-3 |
| `slot_id` is missing or is not a string | TBD-4 | TBD-4 |

## Side effects

None

## Open items

- `TBD-1`: when a delivery fails and is scheduled again, does the change count start over? Ops must decide.
- `TBD-2`: in what order does the system run the checks, and which error wins when several conditions apply?
- `TBD-3`: which HTTP status and error code does a caller who is not a customer get?
- `TBD-4`: which HTTP status and error code does the system return when `slot_id` is missing or is not a string?
