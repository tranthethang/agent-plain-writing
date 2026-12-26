## Identity

- Method and path: `PATCH /v1/parcels/{parcel_id}/delivery-slot`
- Purpose: change the delivery slot of a parcel. The customer opens the parcel in the app and picks another time slot.
- Caller: the courier app, used by a customer.
- Authorization: only the customer role may call this endpoint. A customer may change only their own parcel.

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
|---|---|---|---|---|
| `parcel_id` | Request | `TBD-1` | Yes | Path parameter |
| `slot_id` | Request | string | Yes | The app takes it from the slot list |
| `parcel_id` | Response | `TBD-1` | Yes | None |
| `slot_start` | Response | string | Yes | ISO 8601 with offset |
| `slot_end` | Response | string | Yes | ISO 8601 with offset |
| `changes_left` | Response | integer | Yes | None |

## Endpoint

Request: `PATCH /v1/parcels/{parcel_id}/delivery-slot`

```json
{"slot_id": "<slot_id from the slot list>"}
```

Success response, status 200 (fields with a known type):

```json
{"slot_start": "<ISO 8601 with offset>", "slot_end": "<ISO 8601 with offset>", "changes_left": 1}
```

## Processing

- Save: the system saves the new slot before it responds. No part of the change runs in the background.
- Change limit: each parcel allows 2 changes.
- Counting: picking the slot at checkout does not count as a change. A rejected request does not use up a change.
- Generates: `changes_left`, the number of changes the customer still has for the parcel.
- Rescheduled delivery: when a delivery fails and is scheduled again, the effect on the change count is `TBD-2`.
- Execution order and error precedence: `TBD-3`.

## Errors

| Condition | HTTP status | Error code |
|---|---|---|
| The caller does not have the customer role | `TBD-4` | `TBD-4` |
| `slot_id` is missing or is not a string | `TBD-5` | `TBD-5` |
| The parcel does not exist | 404 | `parcel_not_found` |
| The parcel belongs to another customer (same response as an unknown parcel, so nobody can probe ids) | 404 | `parcel_not_found` |
| The parcel is not `scheduled` (for example, it is `out_for_delivery`) | 409 | `parcel_not_changeable` |
| The parcel has already used its 2 changes | 409 | `change_limit_reached` |
| The selected slot is full | 409 | `slot_full` |

## Side effects

None

## Open items

- `TBD-1`: what is the type of `parcel_id`?
- `TBD-2`: when a failed delivery is scheduled again, does the change count start over? Ops has to decide.
- `TBD-3`: in what order does the system run the checks, and which error wins when several apply?
- `TBD-4`: which HTTP status and error code does a caller without the customer role receive?
- `TBD-5`: which HTTP status and error code does the system return when `slot_id` is missing or is not a string?
