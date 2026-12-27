## Thông tin chung

- Method và path: `PATCH /v1/parcels/{parcel_id}/delivery-slot`
- Mục đích: khách mở kiện hàng trong app và đổi sang khung giờ giao khác.
- Bên gọi: app giao hàng.
- Phân quyền: chỉ khách được gọi, và chỉ với kiện hàng của chính mình. Không vai trò nào khác được gọi.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|---|
| `parcel_id` (path) | Yêu cầu | string | Có | Không |
| `slot_id` (body) | Yêu cầu | string | Có | App lấy giá trị từ danh sách khung giờ |
| `parcel_id` | Phản hồi | string | Có | Không |
| `slot_start` | Phản hồi | string | Có | ISO 8601, có offset |
| `slot_end` | Phản hồi | string | Có | ISO 8601, có offset |
| `changes_left` | Phản hồi | integer | Có | Số lần khách còn được đổi khung giờ cho kiện này |

## Endpoint

Yêu cầu:

```http
PATCH /v1/parcels/p-123/delivery-slot
```

```json
{"slot_id": "s-456"}
```

Phản hồi, status 200:

```json
{"parcel_id": "p-123", "slot_start": "2026-12-28T09:00:00+07:00", "slot_end": "2026-12-28T11:00:00+07:00", "changes_left": 1}
```

## Xử lý

- Lưu: hệ thống phải lưu xong khung giờ mới rồi mới trả lời. Không có phần nào chạy nền.
- Đếm lượt: mỗi kiện hàng có tối đa 2 lần đổi, mỗi lần đổi thành công tính một lượt.
- Lúc đặt hàng: việc chọn khung giờ khi đặt hàng không được tính là một lần đổi.
- Yêu cầu bị từ chối: hệ thống không được trừ lượt đổi.
- Giao lại: cách tính số lần đổi sau khi giao không thành công và hẹn giao lại là `TBD-1`.
- Thứ tự kiểm tra và lỗi ưu tiên: `TBD-2`.

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
|---|---|---|
| Kiện hàng không tồn tại | 404 | `parcel_not_found` |
| Kiện hàng là của người khác (trả giống hệt trường hợp không tồn tại để không ai dò được id) | 404 | `parcel_not_found` |
| Trạng thái kiện hàng không phải `scheduled`, ví dụ `out_for_delivery` | 409 | `parcel_not_changeable` |
| Kiện hàng đã hết 2 lần đổi | 409 | `change_limit_reached` |
| Khung giờ được chọn đã đầy | 409 | `slot_full` |
| Thiếu `slot_id` hoặc `slot_id` không phải string | `TBD-3` | `TBD-3` |
| `slot_id` không có trong danh sách khung giờ | `TBD-4` | `TBD-4` |
| Người gọi không phải khách | `TBD-5` | `TBD-5` |

## Tác dụng phụ

Không có

## Vấn đề còn mở

- `TBD-1`: khi giao không thành công và hẹn giao lại, số lần đổi có tính lại từ đầu không? Bên vận hành quyết định.
- `TBD-2`: hệ thống kiểm tra theo thứ tự nào, và trả lỗi nào khi nhiều điều kiện lỗi cùng đúng?
- `TBD-3`: hệ thống trả mã HTTP và mã lỗi nào khi thiếu `slot_id` hoặc `slot_id` sai kiểu?
- `TBD-4`: hệ thống trả mã HTTP và mã lỗi nào khi `slot_id` không có trong danh sách khung giờ?
- `TBD-5`: hệ thống trả mã HTTP và mã lỗi nào khi người gọi không phải khách?

<!-- report -->
Các điểm tôi suy ra hoặc tự đặt:
- Mã `parcel_not_changeable` được áp dụng cho mọi trạng thái khác `scheduled`, trong khi chat chỉ nêu ví dụ `out_for_delivery`.
- `parcel_id` được ghi kiểu string vì là một phần của URL.
- Các giá trị trong ví dụ request và response (id, ngày giờ, offset `+07:00`, `changes_left`) chỉ để minh họa.
