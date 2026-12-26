## Tổng quan

Endpoint này đổi khung giờ giao của một kiện hàng. Khách hàng mở kiện hàng trong app, chọn khung giờ khác, rồi app gọi endpoint.

## Endpoint và request

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

| Trường | Vị trí | Bắt buộc | Quy tắc |
| --- | --- | --- | --- |
| `parcel_id` | path | Có | Kiện hàng cần đổi khung giờ |
| `slot_id` | body | Có | string; app lấy từ danh sách khung giờ |

## Quyền và quy tắc nghiệp vụ

- Chỉ khách hàng gọi endpoint này. Không có vai trò nào khác.
- Khi kiện hàng không tồn tại hoặc thuộc về người khác, hệ thống phải trả cùng một lỗi 404 `parcel_not_found`, để không ai dò được id.
- Hệ thống chỉ được đổi khung giờ khi kiện hàng đang ở trạng thái `scheduled`.
- Khách hàng được đổi tối đa 2 lần cho mỗi kiện hàng.
- Hệ thống không được tính lần chọn khung giờ lúc đặt hàng là một lần đổi.
- Hệ thống không được trừ lượt đổi khi từ chối request.

## Phản hồi khi thành công

Hệ thống lưu khung giờ mới, sau đó trả status 200.

| Trường | Quy tắc |
| --- | --- |
| `parcel_id` | Kiện hàng vừa đổi khung giờ |
| `slot_start` | Giờ bắt đầu khung giờ, theo ISO 8601, có offset |
| `slot_end` | Giờ kết thúc khung giờ, theo ISO 8601, có offset |
| `changes_left` | integer; số lần khách hàng còn được đổi |

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
| --- | --- | --- |
| Kiện hàng không tồn tại | 404 | `parcel_not_found` |
| Kiện hàng của người khác | 404 | `parcel_not_found` |
| Kiện hàng đã `out_for_delivery` | 409 | `parcel_not_changeable` |
| Khung giờ đã đầy | 409 | `slot_full` |
| Kiện hàng đã hết 2 lần đổi | 409 | `change_limit_reached` |

## Xử lý và tác dụng phụ

Hệ thống phải lưu xong khung giờ mới rồi mới trả lời. Không có việc nào chạy nền.

## Test case

| Trường hợp | Kết quả mong đợi |
| --- | --- |
| Kiện `scheduled` chưa đổi lần nào, khung giờ mới còn chỗ | 200, đủ bốn trường trả về, `changes_left` bằng một, khung giờ mới đã được lưu |
| Đổi lần thứ hai cho cùng kiện đó | 200, `changes_left` bằng không |
| Đổi thêm một lần sau khi đã hết lượt | 409 `change_limit_reached` |
| Kiện đã chọn khung giờ lúc đặt hàng, đổi lần đầu | 200, `changes_left` bằng một |
| Kiện chưa đổi lần nào, request bị từ chối vì `slot_full`, sau đó đổi sang khung giờ còn chỗ | Lần đầu 409 `slot_full`; lần sau 200, `changes_left` bằng một |
| Kiện đang `out_for_delivery` | 409 `parcel_not_changeable` |
| `parcel_id` không tồn tại | 404 `parcel_not_found` |
| `parcel_id` là kiện của khách hàng khác | 404 `parcel_not_found`, giống hệt trường hợp không tồn tại |
| Kiểm tra `slot_start` và `slot_end` trong phản hồi 200 | Đúng ISO 8601 và có offset |

## Câu hỏi còn mở

- Khi giao không thành công và hẹn giao lại, số lần đổi có được tính lại từ đầu không? Bộ phận vận hành cần quyết định.
- Ngoài `out_for_delivery`, các trạng thái khác `scheduled` có trả 409 `parcel_not_changeable` không?
- Hệ thống trả mã HTTP và mã lỗi nào khi thiếu `slot_id`, `slot_id` sai kiểu, hoặc không ứng với khung giờ nào?
- Khi khách hàng chọn đúng khung giờ hiện tại, hệ thống xử lý thế nào và có trừ lượt đổi không?
- Khi một request vi phạm nhiều điều kiện 409 cùng lúc, hệ thống trả mã lỗi nào?
