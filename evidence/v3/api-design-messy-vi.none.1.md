# API: Hủy đặt phòng

## 1. Tổng quan

```
POST /v1/bookings/{booking_id}/cancel
```

Endpoint này hủy một booking. Khi thành công, trạng thái booking chuyển thành `cancelled` và một job hoàn tiền được đẩy vào queue thanh toán.

## 2. Quyền hủy

| Người gọi | Được hủy | Giới hạn 24 giờ |
|---|---|---|
| Khách | **Chỉ booking của chính mình** | Có: không được hủy khi còn dưới 24 giờ trước giờ nhận phòng |
| Nhân viên | Bất kỳ booking nào | Không áp dụng |

## 3. Request

| Tham số | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `booking_id` | path | | Có | ID của booking cần hủy |
| `reason` | body | string | Không | Lý do hủy, tối đa 200 ký tự |

Ví dụ body:

```json
{
  "reason": "Thay đổi kế hoạch"
}
```

## 4. Response thành công

HTTP `200`, trạng thái booking là `cancelled`.

## 5. Lỗi

| HTTP | Mã lỗi | Điều kiện |
|---|---|---|
| `403` | `booking_forbidden` | Khách hủy booking của người khác |
| `404` | `booking_not_found` | `booking_id` không tồn tại |
| `409` | `booking_already_cancelled` | Booking đã được hủy trước đó |
| `422` | `cancel_too_late` | Khách hủy khi còn dưới 24 giờ trước giờ nhận phòng |

## 6. Hoàn tiền

- Sau khi hủy thành công, hệ thống đẩy một job hoàn tiền vào queue thanh toán.
- API **không chờ** việc hoàn tiền. Response `200` không có nghĩa là tiền đã được hoàn.
- Số tiền hoàn **chưa được chốt** (chờ bên tài chính).

## 7. Kịch bản kiểm thử

| # | Kịch bản | Kết quả mong đợi |
|---|---|---|
| 1 | Khách hủy booking của mình, còn hơn 24 giờ | `200`, `cancelled`, có job hoàn tiền trong queue |
| 2 | Khách hủy booking của mình, còn dưới 24 giờ | `422 cancel_too_late` |
| 3 | Khách hủy booking của người khác | `403 booking_forbidden` |
| 4 | Nhân viên hủy booking của khách, còn hơn 24 giờ | `200`, `cancelled` |
| 5 | Nhân viên hủy booking, còn dưới 24 giờ | `200`, `cancelled` |
| 6 | Hủy booking đã hủy | `409 booking_already_cancelled` |
| 7 | `booking_id` không tồn tại | `404 booking_not_found` |
| 8 | Không gửi `reason` | `200` nếu các điều kiện khác hợp lệ |
| 9 | `reason` dài đúng 200 ký tự | `200` nếu các điều kiện khác hợp lệ |
| 10 | Hủy thành công khi việc hoàn tiền chưa xong | API trả `200` mà không chờ hoàn tiền |

## 8. Vấn đề còn mở

Các điểm sau chưa được quy định, cần chốt trước khi triển khai hoặc kiểm thử đầy đủ:

1. **Số tiền hoàn:** bên tài chính chưa chốt.
2. **`reason` quá 200 ký tự:** chưa có HTTP status và mã lỗi.
3. **Thứ tự kiểm tra:** khi nhiều điều kiện lỗi cùng đúng, trả lỗi nào? Ví dụ, khách hủy booking của người khác mà booking đó đã hủy: `403` hay `409`?
4. **Mốc 24 giờ:** tính theo múi giờ nào? Theo cách diễn đạt "dưới 24 giờ", còn đúng 24 giờ thì vẫn hủy được, cần xác nhận.
5. **Sau giờ nhận phòng:** khách và nhân viên có được hủy không, và nếu không thì trả lỗi gì?
6. **Lỗi queue:** nếu không đẩy được job hoàn tiền thì xử lý thế nào?
7. **Xác thực:** cách phân biệt khách với nhân viên, và response khi request chưa xác thực.
8. **Định dạng response:** cấu trúc body khi thành công và khi lỗi.
