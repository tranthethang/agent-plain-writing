# API đổi khung giờ giao hàng

## Phạm vi

API cho phép khách hàng đổi khung giờ giao của một kiện hàng. Khách mở kiện hàng trong app rồi chọn khung giờ khác.

Chỉ khách hàng gọi API này, không có vai trò nào khác. Khách chỉ đổi được kiện hàng của mình.

## Endpoint

```
PATCH /v1/parcels/{parcel_id}/delivery-slot
```

### Request

| Tham số | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `parcel_id` | path | | Có | Kiện hàng cần đổi khung giờ |
| `slot_id` | body | string | Có | Khung giờ mới. App lấy giá trị này từ danh sách khung giờ |

```json
{
  "slot_id": "<slot_id>"
}
```

## Quy tắc nghiệp vụ

1. **Trạng thái kiện hàng:** chỉ đổi được khi kiện đang `scheduled`.
2. **Giới hạn số lần đổi:** tối đa **2 lần cho mỗi kiện hàng**.
3. **Chọn khung giờ lúc đặt hàng** không tính là một lần đổi.
4. **Request bị từ chối** không bị trừ lượt đổi.
5. **Xử lý đồng bộ:** khung giờ mới được lưu xong rồi API mới trả lời. Không có bước nào chạy nền.

## Response thành công: `200`

| Field | Kiểu | Mô tả |
|---|---|---|
| `parcel_id` | | Kiện hàng vừa đổi |
| `slot_start` | ISO 8601, có offset | Thời điểm bắt đầu khung giờ |
| `slot_end` | ISO 8601, có offset | Thời điểm kết thúc khung giờ |
| `changes_left` | integer | Số lần khách còn được đổi |

```json
{
  "parcel_id": "<parcel_id>",
  "slot_start": "<ISO 8601 có offset>",
  "slot_end": "<ISO 8601 có offset>",
  "changes_left": "<integer>"
}
```

## Lỗi

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| `404` | `parcel_not_found` | Kiện hàng không tồn tại, hoặc là của người khác |
| `409` | `parcel_not_changeable` | Kiện hàng đã `out_for_delivery` |
| `409` | `change_limit_reached` | Kiện hàng đã dùng hết 2 lần đổi |
| `409` | `slot_full` | Khung giờ được chọn đã đầy |

Kiện của người khác phải trả về lỗi giống hệt kiện không tồn tại, để không ai dò được id.

## Gợi ý kiểm thử

| # | Tình huống | Kết quả mong đợi |
|---|---|---|
| 1 | Kiện `scheduled`, chưa đổi lần nào, khung giờ còn chỗ | `200`, `changes_left` = 1 |
| 2 | Đổi thành công lần thứ hai | `200`, `changes_left` = 0 |
| 3 | Đổi lần thứ ba | `409 change_limit_reached` |
| 4 | Kiện đã chọn khung giờ lúc đặt hàng, đổi lần đầu | `200`, `changes_left` = 1 |
| 5 | Kiện `out_for_delivery` | `409 parcel_not_changeable` |
| 6 | Khung giờ đã đầy | `409 slot_full` |
| 7 | Bị `slot_full`, sau đó đổi sang khung giờ còn chỗ (lần đổi đầu tiên) | `200`, `changes_left` = 1 |
| 8 | `parcel_id` không tồn tại | `404 parcel_not_found` |
| 9 | Kiện của khách khác | `404 parcel_not_found`, giống hệt tình huống 8 |

## Câu hỏi còn mở

**Cần bộ phận vận hành quyết định:** nếu giao không thành công và được hẹn giao lại, số lần đổi có tính lại từ đầu không?

**Chưa được nêu, cần làm rõ trước khi triển khai hoặc kiểm thử:**

- Thiếu `slot_id`, `slot_id` sai kiểu hoặc không tồn tại thì trả về lỗi gì?
- Kiện ở trạng thái khác ngoài `scheduled` và `out_for_delivery` có trả về `409 parcel_not_changeable` không?
- Khách chọn lại đúng khung giờ hiện tại thì xử lý thế nào, và có bị trừ lượt không?
- Khi một request vi phạm nhiều điều kiện cùng lúc, mã lỗi nào được ưu tiên?
- API xác thực khách hàng bằng cách nào, và trả về gì khi xác thực thất bại?
- Body của response lỗi có cấu trúc ra sao?
