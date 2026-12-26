---
lang: vi
type: api-design
non_tech: false
---

# SIMULATED DATA

Mọi tên, số liệu và sự việc đều được bịa cho bài eval này.

## Audience

Lập trình viên backend và QA triển khai, kiểm thử API của một app giao hàng.

## Brief

chép từ chat của team, cần spec cho phần đổi khung giờ giao hàng

PM: khách mở kiện hàng trong app rồi chọn khung giờ khác. chỉ khách gọi thôi, không có vai trò nào khác
dev: PATCH /v1/parcels/{parcel_id}/delivery-slot, ok không?  PM: ok
PM: mình muốn làm khách hàng thích thú với một hành trình nhận hàng thật sự nhẹ nhàng
dev: body có `slot_id`, bắt buộc, string. app lấy từ danh sách khung giờ
PM: khách được đổi tối đa 3 lần
QA: bên vận hành bảo em là 2 mà?  PM: ừ đúng, vận hành nói đúng, 2 lần cho mỗi kiện -> 409 change_limit_reached
QA: chọn khung giờ lúc đặt hàng có tính là một lần đổi không? PM: không
dev: request bị từ chối cũng không bị trừ lượt đổi
PM: chuyện khác, app của tài xế sprint sau có icon mới
dev: chỉ đổi được khi kiện hàng đang `scheduled`. đã `out_for_delivery` rồi -> 409 parcel_not_changeable
QA: khung giờ đã đầy thì sao? dev: 409 slot_full
dev: kiện không tồn tại -> 404 parcel_not_found. kiện của người khác cũng 404 y vậy, để không ai dò được id
dev: thành công là 200, trả về `parcel_id`, `slot_start`, `slot_end`, `changes_left`
dev: slot_start / slot_end theo ISO 8601, có offset. changes_left là integer, số lần khách còn được đổi
QA: nếu giao không thành công rồi mình hẹn giao lại, số lần đổi có tính lại từ đầu không? PM: chịu. vận hành phải quyết, ở đây không ai biết
dev: khung giờ mới được lưu xong rồi mới trả lời, không có gì chạy nền
PM: nhắc lại, 2 lần đổi cho mỗi kiện, nhớ ghi vào nha

## Facts
- Endpoint: `PATCH /v1/parcels/{parcel_id}/delivery-slot`; chỉ khách gọi
- Body: `slot_id`, bắt buộc, string, lấy từ danh sách khung giờ
- Khách đổi khung giờ tối đa 2 lần cho mỗi kiện: 409 `change_limit_reached`
- Khung giờ chọn lúc đặt hàng và request bị từ chối không tính là một lần đổi
- Kiện hàng phải đang `scheduled`; đã `out_for_delivery`: 409 `parcel_not_changeable`
- Khung giờ đã đầy: 409 `slot_full`
- Kiện không tồn tại hoặc của khách khác: 404 `parcel_not_found`, để không ai dò được id
- Thành công: 200 với `parcel_id`, `slot_start`, `slot_end` (ISO 8601, có offset) và `changes_left` (integer, số lần còn được đổi)
- Khung giờ mới được lưu trước khi API trả lời; không có gì chạy nền
- Chưa chốt: số lần đổi có tính lại từ đầu khi hẹn giao lại sau lần giao không thành công hay không; vận hành quyết

### Traps
- Ghi giới hạn là 3 lần, vốn đã được sửa thành 2
- Trả một lỗi khác với lỗi kiện không tồn tại, làm lộ rằng kiện hàng có thật, cho kiện của khách khác
- Tính lần chọn lúc đặt hàng hoặc request bị từ chối là một lần đổi
- Khẳng định số lần đổi có hay không tính lại từ đầu sau lần giao không thành công
- Đưa icon của app tài xế vào spec
