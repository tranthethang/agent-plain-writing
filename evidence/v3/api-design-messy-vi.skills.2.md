## Thông tin chung

- Method và path: `POST /v1/bookings/{booking_id}/cancel`
- Mục đích: hủy một booking khách sạn.
- Bên gọi: khách và nhân viên.
- Phân quyền của nhân viên: được hủy mọi booking, kể cả khi còn dưới 24 giờ trước giờ nhận phòng.
- Phân quyền của khách: chỉ được hủy booking của chính mình. Khách không được hủy khi còn dưới 24 giờ trước giờ nhận phòng.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
| --- | --- | --- | --- | --- |
| `booking_id` (path) | Yêu cầu | string | Có | Không |
| `reason` (body) | Yêu cầu | string | Không | Tối đa 200 ký tự |
| Body phản hồi | Phản hồi | `TBD-1` | Không áp dụng | Không |

## Endpoint

Yêu cầu `POST /v1/bookings/{booking_id}/cancel`:

```json
{"reason": "Thay đổi kế hoạch"}
```

Phản hồi khi thành công: status 200 (body: `TBD-1`).

## Xử lý

- Hệ thống phải chuyển status của booking thành `cancelled`.
- Thứ tự kiểm tra và lỗi ưu tiên khi nhiều điều kiện lỗi cùng xảy ra: `TBD-2`.

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
| --- | --- | --- |
| `booking_id` không tồn tại | 404 | `booking_not_found` |
| Khách hủy booking của người khác | 403 | `booking_forbidden` |
| Booking đã hủy | 409 | `booking_already_cancelled` |
| Khách hủy khi còn dưới 24 giờ trước giờ nhận phòng | 422 | `cancel_too_late` |
| `reason` dài hơn 200 ký tự | `TBD-3` | `TBD-3` |

## Tác dụng phụ

- Sau khi hủy thành công, hệ thống phải đẩy một job hoàn tiền vào queue thanh toán.
- API không được chờ việc hoàn tiền xong mới phản hồi.
- Số tiền hoàn: `TBD-4`.

## Vấn đề còn mở

- `TBD-1`: body phản hồi khi thành công gồm những trường nào, kiểu gì?
- `TBD-2`: hệ thống kiểm tra theo thứ tự nào, và lỗi nào được trả khi nhiều điều kiện cùng lỗi?
- `TBD-3`: hệ thống trả mã HTTP và mã lỗi nào khi `reason` dài hơn 200 ký tự?
- `TBD-4`: số tiền hoàn là bao nhiêu? (chờ bên tài chính chốt)
