## Tổng quan

Endpoint này đổi khung giờ giao của một kiện hàng. Khách mở kiện hàng trong app, chọn khung giờ khác, rồi app gọi endpoint.

## Endpoint và request

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

| Trường | Vị trí | Bắt buộc | Quy tắc |
| --- | --- | --- | --- |
| `parcel_id` | path | Có | Kiện hàng cần đổi khung giờ |
| `slot_id` | body | Có | string. App lấy giá trị này từ danh sách khung giờ |

## Quyền và quy tắc nghiệp vụ

- Chỉ khách hàng gọi endpoint này, không có vai trò nào khác.
- Khi kiện hàng không tồn tại hoặc thuộc về người khác, hệ thống phải trả cùng một lỗi 404 `parcel_not_found`. Nhờ vậy không ai dò được id.
- Hệ thống chỉ được đổi khung giờ khi kiện hàng đang ở trạng thái `scheduled`.
- Khách được đổi tối đa 2 lần cho mỗi kiện hàng.
- Lần chọn khung giờ lúc đặt hàng không được tính là một lần đổi.
- Hệ thống không được trừ lượt đổi khi từ chối request.

## Phản hồi khi thành công

Hệ thống trả HTTP 200 với các trường sau.

| Trường | Quy tắc |
| --- | --- |
| `parcel_id` | Kiện hàng vừa đổi khung giờ |
| `slot_start` | Thời điểm bắt đầu khung giờ, theo ISO 8601, có offset |
| `slot_end` | Thời điểm kết thúc khung giờ, theo ISO 8601, có offset |
| `changes_left` | integer. Số lần khách còn được đổi |

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
| --- | --- | --- |
| Kiện hàng không tồn tại | 404 | `parcel_not_found` |
| Kiện hàng thuộc về người khác | 404 | `parcel_not_found` |
| Kiện hàng đã `out_for_delivery` | 409 | `parcel_not_changeable` |
| Khung giờ đã đầy | 409 | `slot_full` |
| Kiện hàng đã hết 2 lần đổi | 409 | `change_limit_reached` |

## Xử lý và tác dụng phụ

Hệ thống phải lưu xong khung giờ mới rồi mới trả lời. Không có việc nào chạy nền.

## Test case

| Trường hợp | Kết quả mong đợi |
| --- | --- |
| Kiện `scheduled` chưa đổi lần nào, khung giờ mới còn chỗ | 200, đủ các trường phản hồi, `changes_left` cho biết còn một lần |
| Kiện đã chọn khung giờ lúc đặt hàng, khách đổi đủ 2 lần | Cả hai lần trả 200. Sau lần cuối, khách không còn lượt đổi |
| Khách đổi thêm một lần sau khi đã đổi 2 lần | 409 `change_limit_reached` |
| Request bị từ chối vì khung giờ đầy, sau đó khách chọn khung giờ còn chỗ | Lần đầu trả 409 `slot_full`. Lần sau trả 200, và lần bị từ chối không làm mất lượt |
| Kiện đã `out_for_delivery` | 409 `parcel_not_changeable` |
| `parcel_id` không tồn tại | 404 `parcel_not_found` |
| Kiện của người khác | 404 `parcel_not_found`, giống hệt trường hợp không tồn tại |
| Đọc dữ liệu đã lưu ngay sau phản hồi 200 | Khung giờ mới đã được lưu |

## Câu hỏi còn mở

- Khi giao không thành công và hẹn giao lại, số lần đổi có tính lại từ đầu không? Bộ phận vận hành phải quyết.
- Kiện ở trạng thái khác `scheduled` và khác `out_for_delivery` thì hệ thống trả mã HTTP và mã lỗi nào?
- Hệ thống trả mã HTTP và mã lỗi nào khi thiếu `slot_id`, `slot_id` không phải string, hoặc không có khung giờ đó?
- Khi khách chọn đúng khung giờ hiện tại, hệ thống trả gì và có trừ lượt đổi không?
- Khi một request vi phạm nhiều điều kiện cùng lúc, hệ thống trả lỗi nào?
