## Tổng quan

Endpoint này đổi khung giờ giao của một kiện hàng. Khách hàng mở kiện hàng trong app, chọn khung giờ khác, và app gọi endpoint.

## Endpoint và request

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

| Trường | Vị trí | Bắt buộc | Quy tắc |
| --- | --- | --- | --- |
| `parcel_id` | path | Có | Kiện hàng cần đổi khung giờ |
| `slot_id` | body | Có | string. App lấy giá trị này từ danh sách khung giờ |

## Quyền và quy tắc nghiệp vụ

- Chỉ khách hàng gọi endpoint này, không có vai trò nào khác.
- Khách hàng chỉ đổi được khung giờ của kiện hàng của mình.
- Hệ thống chỉ được đổi khung giờ khi kiện hàng đang ở trạng thái `scheduled`.
- Mỗi kiện hàng được đổi khung giờ tối đa 2 lần.
- Lần chọn khung giờ lúc đặt hàng không được tính là một lần đổi.
- Request bị từ chối không được trừ lượt đổi.

## Phản hồi khi thành công

Hệ thống trả HTTP 200 sau khi đã lưu khung giờ mới.

| Trường | Quy tắc |
| --- | --- |
| `parcel_id` | Kiện hàng vừa đổi khung giờ |
| `slot_start` | Thời điểm bắt đầu khung giờ, theo ISO 8601, có offset |
| `slot_end` | Thời điểm kết thúc khung giờ, theo ISO 8601, có offset |
| `changes_left` | integer. Số lần khách hàng còn được đổi cho kiện hàng này |

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
| --- | --- | --- |
| Kiện hàng không tồn tại | 404 | `parcel_not_found` |
| Kiện hàng thuộc về khách hàng khác | 404 | `parcel_not_found` |
| Kiện hàng đã ở trạng thái `out_for_delivery` | 409 | `parcel_not_changeable` |
| Kiện hàng đã đổi khung giờ đủ 2 lần | 409 | `change_limit_reached` |
| Khung giờ được chọn đã đầy | 409 | `slot_full` |

Phản hồi cho kiện hàng của khách hàng khác phải giống hệt phản hồi cho kiện hàng không tồn tại. Nhờ vậy không ai dò được `parcel_id`.

## Xử lý và tác dụng phụ

Hệ thống phải lưu xong khung giờ mới rồi mới trả lời. Không có việc nào chạy nền.

## Test case

| Trường hợp | Kết quả mong đợi |
| --- | --- |
| Kiện `scheduled` chưa đổi lần nào, chọn khung giờ còn chỗ | 200, đủ các trường phản hồi, `changes_left` bằng một |
| Kiện đã chọn khung giờ lúc đặt hàng, đổi lần đầu | 200, `changes_left` bằng một |
| Cùng kiện đó, đổi lần thứ hai | 200, `changes_left` bằng không |
| Cùng kiện đó, đổi thêm một lần quá giới hạn | 409 `change_limit_reached` |
| Một request bị từ chối vì `slot_full`, sau đó đổi sang khung giờ còn chỗ | Request sau trả 200, lượt đổi không bị trừ cho request bị từ chối |
| Đọc `slot_start` và `slot_end` sau khi đổi thành công | Đúng khung giờ đã chọn, theo ISO 8601, có offset |
| Khung giờ được chọn đã đầy | 409 `slot_full` |
| Kiện ở trạng thái `out_for_delivery` | 409 `parcel_not_changeable` |
| `parcel_id` không tồn tại | 404 `parcel_not_found` |
| `parcel_id` của khách hàng khác | 404 `parcel_not_found`, giống hệt trường hợp không tồn tại |

## Câu hỏi còn mở

- Khi giao không thành công và kiện hàng được hẹn giao lại, số lần đổi có tính lại từ đầu không? Bên vận hành cần quyết định.
- Khi kiện hàng ở trạng thái khác `scheduled` và `out_for_delivery`, hệ thống trả mã HTTP và mã lỗi nào?
- Hệ thống trả mã HTTP và mã lỗi nào khi thiếu `slot_id` hoặc `slot_id` không phải string?
- Hệ thống trả mã HTTP và mã lỗi nào khi `slot_id` không ứng với khung giờ nào?
- Khi khách hàng chọn đúng khung giờ hiện tại, hệ thống xử lý thế nào và có trừ lượt đổi không?
- Khi một request vi phạm nhiều điều kiện cùng lúc, hệ thống trả lỗi nào trước?
