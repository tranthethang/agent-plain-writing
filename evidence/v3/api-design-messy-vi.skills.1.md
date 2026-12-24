## Thông tin chung

- Method và path: `POST /v1/bookings/{booking_id}/cancel`
- Mục đích: hủy một booking khách sạn.
- Bên gọi: khách và nhân viên.
- Phân quyền của khách: chỉ được hủy booking của chính mình. Khách không được hủy khi còn dưới 24 giờ trước giờ nhận phòng.
- Phân quyền của nhân viên: được hủy bất kỳ booking nào, kể cả khi còn dưới 24 giờ trước giờ nhận phòng.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|---|
| `booking_id` (path) | Yêu cầu | `TBD-1` | Có | Không |
| `reason` (body) | Yêu cầu | string | Không | Tối đa 200 ký tự |
| `TBD-2` | Phản hồi | `TBD-2` | Không áp dụng | Không |

## Endpoint

Yêu cầu `POST /v1/bookings/{booking_id}/cancel`:

```json
{"reason": "Đổi lịch đi"}
```

Phản hồi, status 200: booking đã hủy (`TBD-2`).

## Xử lý

- Khi hủy thành công, hệ thống phải đổi `status` của booking thành `cancelled`.
- Thứ tự kiểm tra và lỗi ưu tiên khi nhiều điều kiện lỗi cùng đúng: `TBD-4`.

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
|---|---|---|
| `booking_id` không tồn tại | 404 | `booking_not_found` |
| Khách hủy booking của người khác | 403 | `booking_forbidden` |
| Booking đã bị hủy trước đó | 409 | `booking_already_cancelled` |
| Khách hủy khi còn dưới 24 giờ trước giờ nhận phòng | 422 | `cancel_too_late` |
| `reason` dài hơn 200 ký tự | `TBD-3` | `TBD-3` |

## Tác dụng phụ

- Sau khi hủy booking, hệ thống phải đẩy một job hoàn tiền vào queue thanh toán.
- API không được chờ việc hoàn tiền xong mới trả phản hồi.
- Số tiền hoàn: `TBD-5`.

## Vấn đề còn mở

- `TBD-1`: `booking_id` có kiểu và định dạng gì?
- `TBD-2`: phản hồi thành công gồm những trường nào, kiểu gì?
- `TBD-3`: hệ thống trả mã HTTP và mã lỗi nào khi `reason` dài hơn 200 ký tự?
- `TBD-4`: hệ thống kiểm tra theo thứ tự nào, và lỗi nào được trả khi nhiều điều kiện cùng đúng?
- `TBD-5`: job hoàn tiền phải hoàn bao nhiêu? (chờ bên tài chính chốt)
