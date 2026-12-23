# Tài liệu thiết kế API: Đọc đơn hàng

Tài liệu dành cho lập trình viên backend và QA phục vụ việc triển khai và kiểm thử API đơn hàng. Mọi quy tắc dưới đây là giả lập.

## 1. Thông tin chung
- **Endpoint:** `GET /v1/orders/{order_id}`
- **Mục đích:** Đọc một đơn hàng.
- **Yêu cầu phi chức năng:** API trả lời nhanh.

## 2. Thuật ngữ (Glossary)
- `order_id`: id của đơn hàng (uuid).
- `status`: trạng thái của đơn hàng.

## 3. Quy tắc nghiệp vụ (Business rules)

### 3.1. Phân quyền
- Chỉ vai trò `owner` và `support` được đọc đơn hàng.
- Các vai trò khác nhận HTTP 403 (`order_forbidden`).

### 3.2. Xác thực và kiểm tra dữ liệu
- Khi `order_id` không phải uuid, API trả HTTP 400 (`order_invalid_id`).
- Khi không có đơn hàng nào mang id đó, API trả HTTP 404 (`order_not_found`).

### 3.3. Phản hồi thành công
- Khi thành công, API trả HTTP 200 và đơn hàng.
- Phản hồi có `order_id` và `status`.
- `status` là một trong các giá trị:
  - `pending`
  - `paid`
  - `shipped`
  - `cancelled`

## 4. Bảng mã phản hồi HTTP

| Mã HTTP | Tình huống / Lỗi | Diễn giải |
| :--- | :--- | :--- |
| **200** | Thành công | Trả về đơn hàng gồm `order_id` và `status` (`pending`, `paid`, `shipped`, hoặc `cancelled`). |
| **400** | `order_invalid_id` | Khi `order_id` không phải uuid. |
| **403** | `order_forbidden` | Khi vai trò không phải là `owner` hoặc `support`. |
| **404** | `order_not_found` | Khi không có đơn hàng nào mang id đó. |
