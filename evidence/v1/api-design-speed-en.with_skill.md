## Identity

- Method and path: `GET /v1/orders/{order_id}`
- Purpose: read one order.
- Authorization: only the roles `owner` and `support` may read an order.
- Response time: the API must respond within `TBD-1`.

## DTO and field mapping

| Field | Direction | Type | Required | Constraint |
|---|---|---|---|---|
| `order_id` | Request | uuid | Yes | Path parameter; must be a valid uuid |
| `order_id` | Response | uuid | None | None |
| `status` | Response | enum | None | `pending`, `paid`, `shipped`, `cancelled` |

## Endpoint

Request:

    GET /v1/orders/550e8400-e29b-41d4-a716-446655440000

Response, status 200:

    {"order_id": "550e8400-e29b-41d4-a716-446655440000", "status": "paid"}

## Processing

- Execution order and error precedence: `TBD-2`.

## Errors

| HTTP | Code | Condition |
|---|---|---|
| 400 | `order_invalid_id` | `order_id` is not a uuid |
| 403 | `order_forbidden` | The caller has a role other than `owner` or `support` |
| 404 | `order_not_found` | No order has the given `order_id` |

## Side effects

None

## Open items

- `TBD-1`: what is the time limit for a response?
- `TBD-2`: execution order and error precedence for the role, uuid, and lookup checks?
