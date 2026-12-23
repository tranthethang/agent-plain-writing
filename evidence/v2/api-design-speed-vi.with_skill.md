## Thông tin chung

- Method và path: `GET /v1/orders/{order_id}`.
- Mục đích: đọc một đơn hàng.
- Phân quyền: chỉ vai trò `owner` và `support` được đọc đơn hàng.
- Thời gian phản hồi: API phải trả lời trong thời hạn `TBD-1`.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
| --- | --- | --- | --- | --- |
| `order_id` | Yêu cầu | uuid | Có | Không |
| `order_id` | Phản hồi | uuid | Có | Không |
| `status` | Phản hồi | enum | Có | `pending`, `paid`, `shipped`, `cancelled` |

## Endpoint

Yêu cầu:

```http
GET /v1/orders/550e8400-e29b-41d4-a716-446655440000
```

Phản hồi, status 200:

```json
{"order_id": "550e8400-e29b-41d4-a716-446655440000", "status": "pending"}
```

## Xử lý

- Hệ thống đọc đơn hàng theo `order_id` và trả về `order_id`, `status`.
- Thứ tự thực thi và ưu tiên lỗi: `TBD-2`.

## Lỗi

| Điều kiện | HTTP | Mã lỗi |
| --- | --- | --- |
| Vai trò khác `owner` và `support` | 403 | `order_forbidden` |
| `order_id` không phải uuid | 400 | `order_invalid_id` |
| Không có đơn hàng mang `order_id` | 404 | `order_not_found` |

## Tác dụng phụ

Không có

## Vấn đề còn mở

- `TBD-1`: thời hạn trả lời tối đa của API là bao nhiêu?
- `TBD-2`: thứ tự kiểm tra và lỗi ưu tiên khi nhiều điều kiện lỗi xảy ra cùng lúc?
