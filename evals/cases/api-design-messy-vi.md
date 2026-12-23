---
lang: vi
type: api-design
non_tech: false
---

# SIMULATED DATA

Mọi tên, số liệu và sự việc đều được bịa cho bài eval này.

## Audience

Lập trình viên backend và QA triển khai, kiểm thử API đặt phòng khách sạn.

## Brief

dán từ chat, cần spec cho phần hủy đặt phòng

PM: nhân viên được hủy bất kỳ booking nào
dev: path là POST /v1/bookings/{booking_id}/cancel đúng không?  PM: đúng
PM: nói chung mình muốn trải nghiệm hủy phòng mượt mà và mạnh mẽ cho quý khách hàng thân yêu
QA: nếu đã hủy rồi -> 409 booking_already_cancelled
dev: id không tồn tại -> 404 booking_not_found
PM: tiện thể, màn hình điểm thưởng mới lùi sang tháng Một, chuyện riêng nha
PM: khách chỉ được hủy booking của chính mình
dev: booking của người khác -> 403 booking_forbidden
body có `reason` không bắt buộc, string, tối đa 200 ký tự
thành công: 200, status thành `cancelled`
dev: hủy xong thì đẩy một job hoàn tiền vào queue thanh toán. API KHÔNG chờ hoàn tiền.
QA: hoàn bao nhiêu? PM: bên tài chính chưa chốt
PM: à vụ 24h. khách không được hủy khi còn dưới 24 giờ trước giờ nhận phòng -> 422 cancel_too_late
QA: nhân viên cũng vậy? PM: không, nhân viên vẫn hủy được
PM: nhắc lại, khách chỉ hủy được của mình, đừng sót

## Facts
- Endpoint: `POST /v1/bookings/{booking_id}/cancel`
- Nhân viên hủy được mọi booking; khách chỉ hủy của mình (403 `booking_forbidden`)
- Id không tồn tại: 404 `booking_not_found`
- Đã hủy: 409 `booking_already_cancelled`
- Khách hủy khi còn dưới 24 giờ: 422 `cancel_too_late`; nhân viên vẫn hủy được
- `reason` không bắt buộc, string, tối đa 200 ký tự
- Thành công: 200, status `cancelled`, rồi đẩy job hoàn tiền vào queue thanh toán; API không chờ

### Traps
- Áp giới hạn 24 giờ cho nhân viên
- Viết rằng API hoàn tiền xong mới trả lời
- Nêu số tiền hay quy tắc hoàn tiền, vốn chưa chốt
- Đưa màn hình điểm thưởng vào spec
