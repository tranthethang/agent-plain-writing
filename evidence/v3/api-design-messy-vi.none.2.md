# API hủy đặt phòng

## 1. Endpoint

```
POST /v1/bookings/{booking_id}/cancel
```

Hủy một booking. Khi hủy thành công, trạng thái booking chuyển thành `cancelled`.

## 2. Phân quyền

| Người gọi | Booking được hủy | Giới hạn 24 giờ |
|---|---|---|
| Khách | Chỉ booking của chính mình | Không được hủy khi còn dưới 24 giờ trước giờ nhận phòng |
| Nhân viên | Bất kỳ booking nào | Không áp dụng |

## 3. Request

**Path parameter**

| Tên | Mô tả |
|---|---|
| `booking_id` | ID của booking cần hủy |

**Body**

| Trường | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|
| `reason` | string | Không | Tối đa 200 ký tự |

## 4. Response thành công

HTTP `200`. Booking có `status` là `cancelled`.

## 5. Lỗi

| HTTP | Mã lỗi | Điều kiện | Áp dụng cho |
|---|---|---|---|
| `403` | `booking_forbidden` | Khách hủy booking của người khác | Khách |
| `404` | `booking_not_found` | `booking_id` không tồn tại | Khách, nhân viên |
| `409` | `booking_already_cancelled` | Booking đã được hủy trước đó | Khách, nhân viên |
| `422` | `cancel_too_late` | Còn dưới 24 giờ trước giờ nhận phòng | Khách |

## 6. Hoàn tiền

Sau khi hủy xong, hệ thống đẩy một job hoàn tiền vào queue thanh toán. API **không chờ** việc hoàn tiền, nên response `200` chỉ xác nhận booking đã hủy, không xác nhận tiền đã được hoàn.

Số tiền hoàn: **chưa chốt** (chờ bộ phận tài chính).

## 7. Kịch bản kiểm thử

| # | Người gọi | Tình huống | Kết quả mong đợi |
|---|---|---|---|
| 1 | Khách | Booking của mình, chưa hủy, còn hơn 24 giờ | `200`, `status` = `cancelled`, có job hoàn tiền trong queue thanh toán |
| 2 | Khách | Booking của mình, chưa hủy, còn đúng 24 giờ | `200` (chỉ chặn khi còn **dưới** 24 giờ) |
| 3 | Khách | Booking của mình, chưa hủy, còn dưới 24 giờ | `422 cancel_too_late` |
| 4 | Khách | Booking của người khác | `403 booking_forbidden` |
| 5 | Nhân viên | Booking bất kỳ, chưa hủy, còn dưới 24 giờ | `200`, `status` = `cancelled` |
| 6 | Khách hoặc nhân viên | `booking_id` không tồn tại | `404 booking_not_found` |
| 7 | Khách hoặc nhân viên | Booking đã hủy | `409 booking_already_cancelled` |
| 8 | Khách | Booking hợp lệ để hủy, không gửi `reason` | `200` |
| 9 | Khách | Booking hợp lệ để hủy, `reason` dài đúng 200 ký tự | `200` |

## 8. Câu hỏi còn mở

| Vấn đề | Cần làm rõ |
|---|---|
| Số tiền hoàn | Công thức hoặc mức hoàn là gì? (Tài chính chưa chốt.) |
| Hoàn tiền khi nhân viên hủy | Cách tính có khác khi khách tự hủy không? |
| `reason` không hợp lệ | Trả HTTP status và mã lỗi nào khi dài hơn 200 ký tự hoặc không phải string? |
| Xác thực | Xác định người gọi là khách hay nhân viên bằng cách nào? Request chưa xác thực trả gì? |
| Nhiều lỗi cùng lúc | Thứ tự kiểm tra ra sao? Ví dụ: khách hủy booking đã hủy của người khác, hoặc booking của mình đã hủy và còn dưới 24 giờ. |
| Mốc 24 giờ | Giờ nhận phòng tính theo múi giờ nào? |
| Sau giờ nhận phòng | Khách và nhân viên có được hủy không? Nếu khách bị chặn, có dùng `cancel_too_late` không? |
| Body của response | Response thành công và response lỗi có cấu trúc như thế nào? |
| Lỗi queue | Nếu đã hủy nhưng đẩy job hoàn tiền thất bại thì xử lý ra sao? |
| Request đồng thời | Hai request hủy cùng một booking cần được xử lý thế nào để không tạo hai job hoàn tiền? |
