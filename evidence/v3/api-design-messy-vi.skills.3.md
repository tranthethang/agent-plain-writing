## Thông tin chung

- Method và path: `POST /v1/bookings/{booking_id}/cancel`
- Mục đích: hủy một booking khách sạn.
- Phân quyền:
  - Nhân viên có thể hủy bất kỳ booking nào, kể cả khi còn dưới 24 giờ trước giờ nhận phòng.
  - Khách chỉ có thể hủy booking của chính mình.
  - Khách không được hủy khi còn dưới 24 giờ trước giờ nhận phòng.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|---|
| `reason` | Yêu cầu | string | Không | Tối đa 200 ký tự |
| `TBD-1` | Phản hồi | `TBD-1` | Không áp dụng | Không |

## Endpoint

Yêu cầu `POST /v1/bookings/{booking_id}/cancel`:

```json
{"reason": "Đổi lịch công tác"}
```

Phản hồi khi thành công: status 200 (body: `TBD-1`).

## Xử lý

- Đổi trạng thái: khi yêu cầu qua mọi phép kiểm tra, hệ thống phải đổi `status` của booking thành `cancelled`.
- Thứ tự kiểm tra và ưu tiên lỗi: `TBD-2`.

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
|---|---|---|
| `booking_id` không tồn tại | 404 | `booking_not_found` |
| Khách hủy booking của người khác | 403 | `booking_forbidden` |
| Booking đã hủy | 409 | `booking_already_cancelled` |
| Khách hủy khi còn dưới 24 giờ trước giờ nhận phòng | 422 | `cancel_too_late` |
| `reason` dài hơn 200 ký tự | `TBD-3` | `TBD-3` |

## Tác dụng phụ

- Sau khi hủy booking, hệ thống phải đẩy một job hoàn tiền vào queue thanh toán.
- API không được chờ việc hoàn tiền xong mới phản hồi.
- Số tiền hoàn: `TBD-4`.

## Vấn đề còn mở

- `TBD-1`: phản hồi thành công trả về những trường nào, kiểu gì?
- `TBD-2`: hệ thống kiểm tra theo thứ tự nào, và trả lỗi nào khi nhiều điều kiện cùng đúng?
- `TBD-3`: hệ thống trả mã HTTP và mã lỗi nào khi `reason` dài hơn 200 ký tự?
- `TBD-4`: mỗi lần hủy hoàn bao nhiêu tiền? (chờ bên tài chính chốt)
