# Thiết kế API: Đổi khung giờ giao hàng

## 1. Tổng quan

Khách hàng mở kiện hàng trong app và chọn một khung giờ giao khác. Chỉ khách hàng gọi API này, không có vai trò nào khác.

```
PATCH /v1/parcels/{parcel_id}/delivery-slot
```

API xử lý đồng bộ: khung giờ mới được lưu xong rồi server mới trả lời, không có tác vụ chạy nền.

## 2. Request

| Tham số | Vị trí | Kiểu | Bắt buộc | Mô tả |
|---|---|---|---|---|
| `parcel_id` | path | (chưa quy định) | Có | Kiện hàng cần đổi khung giờ |
| `slot_id` | body | string | Có | Khung giờ mới, app lấy từ danh sách khung giờ |

```json
{
  "slot_id": "<slot_id>"
}
```

## 3. Quy tắc nghiệp vụ

- Chỉ đổi được khi kiện hàng đang ở trạng thái `scheduled`.
- Mỗi kiện được đổi **tối đa 2 lần**.
- Việc chọn khung giờ lúc đặt hàng không tính là một lần đổi.
- Request bị từ chối không bị trừ lượt đổi.
- Khách chỉ đổi được kiện hàng của mình.

## 4. Response thành công: `200`

| Trường | Kiểu | Mô tả |
|---|---|---|
| `parcel_id` | (chưa quy định) | Kiện hàng vừa đổi |
| `slot_start` | ISO 8601, có offset | Thời điểm bắt đầu khung giờ mới |
| `slot_end` | ISO 8601, có offset | Thời điểm kết thúc khung giờ mới |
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
| `404` | `parcel_not_found` | Kiện hàng không tồn tại, hoặc là của người khác |
| `409` | `parcel_not_changeable` | Kiện hàng đã `out_for_delivery` |
| `409` | `change_limit_reached` | Kiện hàng đã dùng hết 2 lần đổi |
| `409` | `slot_full` | Khung giờ được chọn đã đầy |

Kiện không tồn tại và kiện của người khác phải trả về lỗi `404` y hệt nhau, để không ai dò được `parcel_id`.

## 6. Kịch bản kiểm thử

| # | Kịch bản | Kết quả mong đợi |
|---|---|---|
| 1 | Đổi lần đầu, kiện `scheduled`, khung giờ còn chỗ | `200`, `changes_left` = 1 |
| 2 | Đổi lần thứ hai | `200`, `changes_left` = 0 |
| 3 | Đổi lần thứ ba | `409 change_limit_reached` |
| 4 | Kiện đã chọn khung giờ lúc đặt hàng, chưa đổi lần nào | Vẫn còn đủ 2 lượt |
| 5 | Chọn khung giờ đã đầy | `409 slot_full` |
| 6 | Sau một request bị từ chối, đổi thành công | Lượt đổi không bị trừ bởi request bị từ chối |
| 7 | Kiện đang `out_for_delivery` | `409 parcel_not_changeable` |
| 8 | `parcel_id` không tồn tại | `404 parcel_not_found` |
| 9 | `parcel_id` của khách khác | `404`, response giống hệt kịch bản 8 |
| 10 | Đọc lại khung giờ ngay sau khi nhận `200` | Khung giờ mới đã được lưu |

## 7. Câu hỏi còn mở

**Nếu giao không thành công và được hẹn giao lại, số lần đổi có tính lại từ đầu không?** Chưa có câu trả lời. Bộ phận vận hành cần quyết định.

## 8. Những điểm chưa được quy định

Cần chốt các điểm sau trước khi triển khai và kiểm thử đầy đủ:

- Cơ chế xác thực khách hàng.
- Kiểu dữ liệu của `parcel_id`.
- Cấu trúc body của response lỗi.
- Phản hồi khi thiếu `slot_id`, `slot_id` sai kiểu hoặc không tồn tại.
- Mã lỗi cho các trạng thái khác `scheduled`, ngoài `out_for_delivery`.
- Thứ tự ưu tiên khi một request vi phạm nhiều điều kiện cùng lúc.
- API cung cấp danh sách khung giờ.
