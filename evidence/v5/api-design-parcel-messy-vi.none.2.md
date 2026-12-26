# Thiết kế API: Đổi khung giờ giao hàng

## 1. Phạm vi

Khách hàng mở kiện hàng trong app và chọn một khung giờ giao khác. API này chỉ dành cho khách hàng, không có vai trò nào khác gọi.

## 2. Endpoint

```
PATCH /v1/parcels/{parcel_id}/delivery-slot
```

| Tham số | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `parcel_id` | path | chưa chốt | có | Kiện hàng cần đổi khung giờ |
| `slot_id` | body | string | có | Khung giờ mới, app lấy từ danh sách khung giờ |

Body request:

```json
{
  "slot_id": "<slot_id>"
}
```

## 3. Quy tắc nghiệp vụ

- Mỗi kiện hàng được đổi khung giờ **tối đa 2 lần**.
- Việc chọn khung giờ lúc đặt hàng không tính là một lần đổi.
- Request bị từ chối không bị trừ lượt đổi.
- Chỉ đổi được khi kiện hàng đang ở trạng thái `scheduled`.
- Khách hàng chỉ đổi được kiện của mình.
- Server xử lý đồng bộ: khung giờ mới được lưu xong rồi mới trả response, không có tác vụ chạy nền.

## 4. Response thành công

`200 OK`

| Trường | Kiểu | Mô tả |
|---|---|---|
| `parcel_id` | chưa chốt | Kiện hàng vừa đổi |
| `slot_start` | ISO 8601, có offset | Thời điểm bắt đầu khung giờ |
| `slot_end` | ISO 8601, có offset | Thời điểm kết thúc khung giờ |
| `changes_left` | integer | Số lần khách còn được đổi |

```json
{
  "parcel_id": "<parcel_id>",
  "slot_start": "<ISO 8601 có offset>",
  "slot_end": "<ISO 8601 có offset>",
  "changes_left": 1
}
```

Ví dụ trên là kết quả sau lần đổi thành công đầu tiên của một kiện.

## 5. Lỗi

| HTTP | Mã lỗi | Khi nào |
|---|---|---|
| 404 | `parcel_not_found` | Kiện hàng không tồn tại, hoặc thuộc về người khác |
| 409 | `change_limit_reached` | Kiện hàng đã được đổi đủ 2 lần |
| 409 | `parcel_not_changeable` | Kiện hàng đã ở trạng thái `out_for_delivery` |
| 409 | `slot_full` | Khung giờ được chọn đã đầy |

Kiện không tồn tại và kiện của người khác phải trả về giống hệt nhau, để không ai dò được id.

## 6. Kịch bản kiểm thử

| # | Điều kiện | Kết quả mong đợi |
|---|---|---|
| 1 | Kiện `scheduled`, chưa đổi lần nào, khung giờ còn chỗ | 200, `changes_left` = 1 |
| 2 | Kiện `scheduled`, đã đổi 1 lần, khung giờ còn chỗ | 200, `changes_left` = 0 |
| 3 | Kiện `scheduled`, đã đổi 2 lần | 409 `change_limit_reached` |
| 4 | Kiện `out_for_delivery` | 409 `parcel_not_changeable` |
| 5 | Khung giờ đã đầy | 409 `slot_full` |
| 6 | `parcel_id` không tồn tại | 404 `parcel_not_found` |
| 7 | Kiện của khách khác | 404 `parcel_not_found`, giống hệt kịch bản 6 |
| 8 | Bị từ chối vì `slot_full`, sau đó đổi sang khung giờ còn chỗ (kiện chưa đổi lần nào) | 200, `changes_left` = 1 |

## 7. Vấn đề còn mở

**Chờ bên vận hành quyết định:**

- Khi giao không thành công và được hẹn giao lại, số lần đổi có được tính lại từ đầu không?

**Chưa được nêu, cần team chốt trước khi triển khai và kiểm thử đầy đủ:**

- Kiện ở trạng thái khác `scheduled` và `out_for_delivery` thì trả mã lỗi nào?
- Thiếu `slot_id`, `slot_id` sai kiểu hoặc không tồn tại thì trả gì?
- Chọn đúng khung giờ hiện tại thì xử lý thế nào, có trừ lượt không?
- Khi request vi phạm nhiều điều kiện cùng lúc, lỗi nào được ưu tiên?
- API xác thực khách hàng bằng cách nào, và trả gì khi xác thực thất bại?
- Body của response lỗi có cấu trúc thế nào?
- Kiểu dữ liệu của `parcel_id` là gì?
