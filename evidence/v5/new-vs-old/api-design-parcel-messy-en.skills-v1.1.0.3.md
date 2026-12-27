## Identity

- Method and path: `PATCH /v1/parcels/{parcel_id}/delivery-slot`
- Purpose: a customer opens a parcel in the app and picks another delivery slot.
- Caller: the app, on behalf of a customer.
- Authorization: only customers may call this endpoint. A customer may change the slot of their own parcel only.

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
|---|---|---|---|---|
| `parcel_id` | Request | string | Yes | Path parameter |
| `slot_id` | Request | string | Yes | Body field; the app takes it from the slot list |
| `parcel_id` | Response | string | Yes | None |
| `slot_start` | Response | string | Yes | ISO 8601 with offset |
| `slot_end` | Response | string | Yes | ISO 8601 with offset |
| `changes_left` | Response | integer | Yes | Number of changes the customer still has for this parcel |

## Endpoint

Request:

```http
PATCH /v1/parcels/{parcel_id}/delivery-slot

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

- Limit: each parcel allows 2 slot changes.
- Counting: the slot picked at checkout does not count as a change.
- Rejected requests: the system must not count a rejected request as a change.
- Saving: the system must save the new slot before it answers. No part of the change runs in the background.
- Rescheduling: when a delivery fails and is scheduled again, the change count follows TBD-1.
- Execution order and error precedence: TBD-2.

## Errors

| Condition | HTTP status | Error code |
|---|---|---|
| The parcel does not exist | 404 | `parcel_not_found` |
| The parcel belongs to another customer (same response as an unknown parcel, so nobody can probe ids) | 404 | `parcel_not_found` |
| The parcel status is not `scheduled` (for example, `out_for_delivery`) | 409 | `parcel_not_changeable` |
| The parcel has already had 2 changes | 409 | `change_limit_reached` |
| The chosen slot is full | 409 | `slot_full` |
| `slot_id` is missing or is not a string | TBD-3 | TBD-3 |
| `slot_id` matches no slot | TBD-4 | TBD-4 |
| The caller is not a customer | TBD-5 | TBD-5 |

## Side effects

None

## Open items

- `TBD-1`: when a failed delivery is scheduled again, does the change count start over? Ops must decide.
- `TBD-2`: in which order does the system run the checks, and which error wins when several fail?
- `TBD-3`: which HTTP status and error code does the system return when `slot_id` is missing or is not a string?
- `TBD-4`: which HTTP status and error code does the system return when `slot_id` matches no slot?
- `TBD-5`: which HTTP status and error code does a caller who is not a customer get?
