# Thiết kế API: Hủy đặt phòng

## 1. Tổng quan

API cho phép khách hàng và nhân viên hủy một booking.

```
POST /v1/bookings/{booking_id}/cancel
```

Khi hủy thành công, trạng thái booking chuyển thành `cancelled` và một job hoàn tiền được đẩy vào queue thanh toán.

## 2. Phân quyền

| Người gọi | Booking được hủy | Giới hạn 24 giờ |
|---|---|---|
| Khách hàng | Chỉ booking của chính mình | Có: không được hủy khi còn dưới 24 giờ trước giờ nhận phòng |
| Nhân viên | Bất kỳ booking nào | Không |

## 3. Request

### Path parameter

| Tên | Mô tả |
|---|---|
| `booking_id` | ID của booking cần hủy |

### Body

| Trường | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|
| `reason` | string | Không | Tối đa 200 ký tự |

Ví dụ:

```json
{
  "reason": "Thay đổi kế hoạch"
}
```

## 4. Response thành công

**HTTP 200**: trạng thái booking chuyển thành `cancelled`.

## 5. Lỗi

| HTTP status | Mã lỗi | Điều kiện |
|---|---|---|
| 403 | `booking_forbidden` | Khách hàng hủy booking của người khác |
| 404 | `booking_not_found` | `booking_id` không tồn tại |
| 409 | `booking_already_cancelled` | Booking đã được hủy trước đó |
| 422 | `cancel_too_late` | Khách hàng hủy khi còn dưới 24 giờ trước giờ nhận phòng |

## 6. Hoàn tiền

Sau khi hủy xong, API đẩy một job hoàn tiền vào queue thanh toán. API **không chờ** việc hoàn tiền hoàn tất, nên response 200 chỉ xác nhận booking đã hủy, không xác nhận tiền đã được hoàn.

Số tiền hoàn: **chưa được quyết định** (chờ bộ phận tài chính chốt).

## 7. Trường hợp cần kiểm thử

| # | Tình huống | Kết quả mong đợi |
|---|---|---|
| 1 | Khách hủy booking của mình, còn từ 24 giờ trở lên | 200, trạng thái `cancelled`, có job hoàn tiền trong queue |
| 2 | Khách hủy booking của mình, còn dưới 24 giờ | 422 `cancel_too_late` |
| 3 | Khách hủy booking của người khác | 403 `booking_forbidden` |
| 4 | Nhân viên hủy booking bất kỳ | 200, trạng thái `cancelled` |
| 5 | Nhân viên hủy khi còn dưới 24 giờ | 200, trạng thái `cancelled` |
| 6 | `booking_id` không tồn tại | 404 `booking_not_found` |
| 7 | Hủy booking đã hủy | 409 `booking_already_cancelled` |
| 8 | Không gửi `reason` | Không bị từ chối vì thiếu `reason` |
| 9 | `reason` dài đúng 200 ký tự | Được chấp nhận |
| 10 | Hoàn tiền chưa xử lý xong | API vẫn trả response, không chờ |

## 8. Câu hỏi còn mở

1. **Số tiền hoàn:** tính thế nào? (Tài chính chưa chốt.)
2. **`reason` quá 200 ký tự:** trả về HTTP status và mã lỗi nào?
3. **Mốc 24 giờ:** giờ nhận phòng được tính theo múi giờ nào?
4. **Nhiều lỗi cùng lúc:** thứ tự kiểm tra ra sao? Ví dụ, khách hủy booking của người khác mà booking đó đã hủy thì trả 403 hay 409?
5. **Cấu trúc response:** body khi thành công và khi lỗi gồm những trường nào?
6. **Xác thực:** cơ chế xác thực là gì, và request chưa xác thực trả về lỗi nào?
7. **Lỗi queue:** nếu đẩy job hoàn tiền thất bại thì API xử lý thế nào?
