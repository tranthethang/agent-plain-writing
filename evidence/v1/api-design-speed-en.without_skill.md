# API Design Document: Get Order

## Overview
This document specifies the design for the endpoint to read one order. It is intended for backend developers and QA engineers who implement and test the API.

## Endpoint
- **Method:** `GET`
- **Path:** `/v1/orders/{order_id}`

## Parameters

### Path Parameters
- `order_id`: The id of the order (uuid).

## Access Control
- Only users with the following roles may read an order:
  - `owner`
  - `support`
- Other roles receive HTTP 403 (`order_forbidden`).

## Business Rules & Responses

### Success Response
- **Status Code:** HTTP 200
- **Content:** The order.
- **Fields:**
  - `order_id`: The id of the order (uuid).
  - `status`: The state of the order. Must be one of:
    - `pending`
    - `paid`
    - `shipped`
    - `cancelled`

### Error Responses
- **HTTP 400 (`order_invalid_id`):** Returned when `order_id` is not a uuid.
- **HTTP 403 (`order_forbidden`):** Returned when accessed by roles other than `owner` and `support`.
- **HTTP 404 (`order_not_found`):** Returned when no order has that `order_id`.

## Performance
- The API responds quickly.

## Glossary
- **`order_id`:** The id of the order (uuid).
- **`status`:** The state of the order.
