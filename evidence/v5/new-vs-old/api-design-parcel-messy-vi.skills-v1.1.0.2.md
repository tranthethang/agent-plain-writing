## Thông tin chung

- Method và path: `PATCH /v1/parcels/{parcel_id}/delivery-slot`
- Mục đích: khách mở kiện hàng trong app và đổi sang khung giờ giao hàng khác.
- Bên gọi: app giao hàng.
- Phân quyền: chỉ khách gọi API này, không có vai trò nào khác.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|---|
| `parcel_id` (path) | Yêu cầu | TBD-4 | Có | Không |
| `slot_id` (body) | Yêu cầu | string | Có | App lấy từ danh sách khung giờ |
| `parcel_id` | Phản hồi | TBD-4 | Có | Không |
| `slot_start` | Phản hồi | string | Có | ISO 8601, có offset |
| `slot_end` | Phản hồi | string | Có | ISO 8601, có offset |
| `changes_left` | Phản hồi | integer | Có | Số lần khách còn được đổi |

## Endpoint

Yêu cầu `PATCH /v1/parcels/{parcel_id}/delivery-slot`:

```json
{"slot_id": "<slot_id>"}
```

Phản hồi, status 200 (ví dụ sau lần đổi đầu tiên):

```json
{"slot_start": "<ISO 8601 có offset>", "slot_end": "<ISO 8601 có offset>", "changes_left": 1}
```

## Xử lý

- Cách đếm: hệ thống không tính lần chọn khung giờ lúc đặt hàng là một lần đổi.
- Request bị từ chối: hệ thống không được trừ lượt đổi.
- Hẹn giao lại: khi giao không thành công và kiện hàng được hẹn giao lại, cách tính số lần đổi là TBD-1.
- Lưu và trả lời: hệ thống phải lưu xong khung giờ mới rồi mới trả lời. Không có bước nào chạy nền.
- Thứ tự kiểm tra và lỗi ưu tiên: TBD-2.

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
|---|---|---|
| Kiện hàng không tồn tại | 404 | `parcel_not_found` |
| Kiện hàng thuộc về người khác (phản hồi phải giống hệt trường hợp không tồn tại, để không ai dò được id) | 404 | `parcel_not_found` |
| Kiện hàng không ở trạng thái `scheduled` (ví dụ đã `out_for_delivery`) | 409 | `parcel_not_changeable` |
| Kiện hàng đã được đổi khung giờ 2 lần | 409 | `change_limit_reached` |
| Khung giờ được chọn đã đầy | 409 | `slot_full` |
| Body thiếu `slot_id` hoặc `slot_id` không phải string | TBD-3 | TBD-3 |

## Tác dụng phụ

Không có

## Vấn đề còn mở

- `TBD-1`: khi giao không thành công và hẹn giao lại, số lần đổi có tính lại từ đầu không? Bên vận hành cần quyết định.
- `TBD-2`: khi một request vi phạm nhiều điều kiện cùng lúc, hệ thống kiểm tra theo thứ tự nào và trả lỗi nào?
- `TBD-3`: hệ thống trả mã HTTP và mã lỗi nào khi thiếu `slot_id` hoặc `slot_id` sai kiểu?
- `TBD-4`: `parcel_id` có kiểu gì?

<!-- report -->
- **Số lần đổi:** tôi ghi 2 lần theo xác nhận sau cùng của PM, không dùng con số 3 nói trước đó.
- **Trạng thái kiện hàng:** dev chỉ nêu ví dụ `out_for_delivery`. Tôi hiểu rằng mọi trạng thái khác `scheduled` đều trả `parcel_not_changeable`.
- **Chưa có trong chat:** trường hợp `slot_id` là string nhưng không có trong danh sách khung giờ. Team nên chốt mã lỗi cho trường hợp này.
- **Đã bỏ:** ý về "hành trình nhận hàng nhẹ nhàng" và icon mới của app tài xế, vì không thuộc spec của API này.
