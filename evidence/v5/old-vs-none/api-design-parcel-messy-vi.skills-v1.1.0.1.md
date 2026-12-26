## Thông tin chung

- Method và path: `PATCH /v1/parcels/{parcel_id}/delivery-slot`
- Mục đích: đổi khung giờ giao của một kiện hàng.
- Bên gọi: app giao hàng, khi khách mở kiện hàng và chọn khung giờ khác.
- Phân quyền: chỉ khách được gọi, không có vai trò nào khác.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|---|
| `parcel_id` (path) | Yêu cầu | string | Có | Không |
| `slot_id` | Yêu cầu | string | Có | Lấy từ danh sách khung giờ |
| `parcel_id` | Phản hồi | string | Có | Không |
| `slot_start` | Phản hồi | string | Có | ISO 8601, có offset |
| `slot_end` | Phản hồi | string | Có | ISO 8601, có offset |
| `changes_left` | Phản hồi | integer | Có | Không |

## Endpoint

Yêu cầu `PATCH /v1/parcels/{parcel_id}/delivery-slot`:

```json
{"slot_id": "<slot_id>"}
```

Phản hồi, status 200:

```json
{
  "parcel_id": "<parcel_id>",
  "slot_start": "<ISO 8601 có offset>",
  "slot_end": "<ISO 8601 có offset>",
  "changes_left": 1
}
```

## Xử lý

- Hạn mức: mỗi kiện hàng được đổi khung giờ tối đa 2 lần.
- Cách đếm: lần chọn khung giờ lúc đặt hàng không tính là một lần đổi.
- Yêu cầu bị từ chối: hệ thống không trừ lượt đổi.
- Giao lại: khi giao không thành công và hẹn giao lại, hệ thống tính số lần đổi theo quy tắc `TBD-1`.
- Giá trị trả về: `changes_left` là số lần khách còn được đổi.
- Thời điểm trả lời: hệ thống lưu xong khung giờ mới rồi mới phản hồi.
- Thứ tự kiểm tra và lỗi ưu tiên khi nhiều điều kiện lỗi cùng đúng: `TBD-3`.

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
|---|---|---|
| Kiện hàng không tồn tại | 404 | `parcel_not_found` |
| Kiện hàng của người khác (phản hồi giống hệt trường hợp không tồn tại, để không ai dò được id) | 404 | `parcel_not_found` |
| Kiện hàng không ở trạng thái `scheduled` (ví dụ đã `out_for_delivery`) | 409 | `parcel_not_changeable` |
| Kiện hàng đã hết lượt đổi | 409 | `change_limit_reached` |
| Khung giờ được chọn đã đầy | 409 | `slot_full` |
| `slot_id` bị thiếu, không phải string, hoặc không có trong danh sách khung giờ | `TBD-2` | `TBD-2` |

## Tác dụng phụ

Không có

## Vấn đề còn mở

- `TBD-1`: khi giao không thành công và hẹn giao lại, số lần đổi có tính lại từ đầu không? (Bộ phận vận hành phải quyết.)
- `TBD-2`: hệ thống trả mã HTTP và mã lỗi nào khi `slot_id` bị thiếu, sai kiểu hoặc không có trong danh sách?
- `TBD-3`: hệ thống kiểm tra theo thứ tự nào, và trả lỗi nào khi nhiều điều kiện lỗi cùng đúng?

<!-- report -->
Các điểm tôi suy ra: `parcel_id`, `slot_start`, `slot_end` được ghi kiểu `string`, còn giá trị trong ví dụ JSON chỉ là chỗ giữ chỗ hoặc minh họa.
