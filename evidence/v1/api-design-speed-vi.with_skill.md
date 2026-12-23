## Thông tin chung

- Method và path: `GET /v1/orders/{order_id}`
- Mục đích: đọc một đơn hàng theo `order_id`.
- Phân quyền: chỉ vai trò `owner` và `support` được đọc đơn hàng.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|---|
| `order_id` | Yêu cầu | uuid | Có | Phải là uuid |
| `order_id` | Phản hồi | uuid | Có | Không |
| `status` | Phản hồi | enum | Có | `pending`, `paid`, `shipped`, `cancelled` |

## Endpoint

Yêu cầu:

    GET /v1/orders/550e8400-e29b-41d4-a716-446655440000

Phản hồi, status 200:

    {"order_id": "550e8400-e29b-41d4-a716-446655440000", "status": "paid"}

## Xử lý

- Thời hạn phản hồi: API phải trả lời trong thời hạn `TBD-1`.
- Thứ tự kiểm tra và lỗi ưu tiên: `TBD-2`.

## Lỗi

| HTTP | Mã | Điều kiện |
|---|---|---|
| 400 | `order_invalid_id` | `order_id` không phải uuid |
| 403 | `order_forbidden` | Người gọi có vai trò khác `owner` và `support` |
| 404 | `order_not_found` | Không có đơn hàng mang `order_id` đó |

## Tác động kèm theo

Không có

## Mục còn mở

- `TBD-1`: thời hạn phản hồi của API là bao lâu?
- `TBD-2`: thứ tự kiểm tra giữa vai trò và định dạng `order_id`, cùng lỗi ưu tiên khi hai phép kiểm tra cùng thất bại?
