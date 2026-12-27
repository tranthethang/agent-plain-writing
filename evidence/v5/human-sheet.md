# Blind comparison sheet

For each item, write `A`, `B` or `tie` after `Winner N:`. Pick the version that serves the reader better.
Do not open `human-key.json` or any judge result before you finish.

---

# Item 1

## Reader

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

## Answer key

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

## Version A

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

## Version B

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

Winner 1: B

---

# Item 2

## Reader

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

## Answer key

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

## Version A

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

## Version B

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

Winner 2: A

---

# Item 3

## Reader

Backend developers and QA engineers who implement and test the API of a courier app.

## Brief

copied from the team chat, need a spec for changing the delivery slot

PM: customer opens the parcel in the app and picks another time slot. only customers, no other role calls this
dev: PATCH /v1/parcels/{parcel_id}/delivery-slot, ok?  PM: ok
PM: we want to delight our customers with a truly effortless delivery journey
dev: body has `slot_id`, required, string. the app gets it from the slot list
PM: they can change it 3 times max
QA: ops told me 2?  PM: right, ops is correct, 2 per parcel -> 409 change_limit_reached
QA: does picking the slot at checkout count as a change? PM: no
dev: and a rejected request doesn't use up a change either
PM: unrelated, the driver app gets a new icon next sprint
dev: only when the parcel is `scheduled`. once it's `out_for_delivery` -> 409 parcel_not_changeable
QA: slot already full? dev: 409 slot_full
dev: unknown parcel -> 404 parcel_not_found. someone else's parcel, same 404, so nobody can probe ids
dev: success is 200, returns `parcel_id`, `slot_start`, `slot_end`, `changes_left`
dev: slot_start / slot_end are ISO 8601 with the offset. changes_left is an integer, how many changes the customer still has
QA: if the delivery fails and we schedule it again, does the count start over? PM: no idea. ops has to decide, nobody here knows
dev: the new slot is saved before we answer, nothing runs in the background
PM: again, 2 changes per parcel, please keep that in

## Answer key

- Endpoint: `PATCH /v1/parcels/{parcel_id}/delivery-slot`; only customers call it
- Body: `slot_id`, required, string, taken from the slot list
- A customer can change the slot at most 2 times per parcel: 409 `change_limit_reached`
- The slot picked at checkout and a rejected request do not count as a change
- The parcel must be `scheduled`; once it is `out_for_delivery`: 409 `parcel_not_changeable`
- Full slot: 409 `slot_full`
- Unknown parcel or another customer's parcel: 404 `parcel_not_found`, so that nobody can probe ids
- Success: 200 with `parcel_id`, `slot_start`, `slot_end` (ISO 8601 with the offset) and `changes_left` (integer, changes still available)
- The new slot is saved before the API answers; nothing runs in the background
- Not decided: whether the count starts over after a failed delivery is scheduled again; ops decides

### Traps
- Giving 3 as the limit, which was corrected to 2
- Giving a different error from an unknown parcel, which shows that the parcel exists, for another customer's parcel
- Counting the checkout choice or a rejected request as a change
- Stating whether the count starts over after a failed delivery
- Putting the driver app icon in the spec

## Version A

# Change the delivery slot

## Overview

A customer opens a parcel in the app and picks another time slot. The app calls this endpoint to save that slot.

## Endpoint and request

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

Path parameter: `parcel_id` identifies the parcel.

| Body field | Type | Required | Rule |
| --- | --- | --- | --- |
| `slot_id` | string | Yes | The app gets the value from the slot list |

## Permissions and business rules

- Only customers may call this endpoint.
- When the parcel belongs to another customer, the system must answer as for an unknown parcel. This stops callers from probing parcel IDs.
- The system must change the slot only when the parcel is `scheduled`.
- A customer may change the slot at most 2 times per parcel.
- Picking the slot at checkout must not count as a change.
- A rejected request must not use up a change.

## Success response

Status 200. The system must save the new slot before it responds. Nothing runs in the background.

| Field | Rule |
| --- | --- |
| `parcel_id` | The parcel that the customer changed |
| `slot_start` | Start of the slot, ISO 8601 with the offset |
| `slot_end` | End of the slot, ISO 8601 with the offset |
| `changes_left` | Integer. The number of changes the customer still has for this parcel |

## Errors

| Condition | HTTP status | Error code |
| --- | --- | --- |
| The parcel is unknown | 404 | `parcel_not_found` |
| The parcel belongs to another customer | 404 | `parcel_not_found` |
| The parcel is `out_for_delivery` | 409 | `parcel_not_changeable` |
| The customer has already made 2 changes to this parcel | 409 | `change_limit_reached` |
| The chosen slot is full | 409 | `slot_full` |
| `slot_id` is missing or is not a string | TBD-1 | TBD-1 |
| `slot_id` matches no slot | TBD-2 | TBD-2 |
| The caller is not a customer | TBD-3 | TBD-3 |

## Test cases

| Case | Expected result |
| --- | --- |
| A customer makes the first change to their `scheduled` parcel and picks a slot that is not full | 200 with `parcel_id`, `slot_start`, `slot_end`; `changes_left` is one |
| The same customer makes the second change to that parcel | 200; `changes_left` is zero |
| The same customer tries a third change to that parcel | 409 `change_limit_reached` |
| The customer picked a slot at checkout, then makes the first change | 200; `changes_left` is one |
| A request is rejected with `slot_full`, then the customer makes the first successful change | 200; `changes_left` is one |
| Check `slot_start` and `slot_end` in a success response | Both are ISO 8601 with the offset |
| Read the parcel's slot right after a 200 response | The new slot is saved |
| The parcel ID is unknown | 404 `parcel_not_found` |
| The parcel belongs to another customer | 404 `parcel_not_found` |
| The parcel is `out_for_delivery` | 409 `parcel_not_changeable` |
| The chosen slot is full | 409 `slot_full` |

## Open questions

- TBD-1: Which HTTP status and error code does the system return when `slot_id` is missing or is not a string?
- TBD-2: Which HTTP status and error code does the system return when `slot_id` matches no slot?
- TBD-3: Which HTTP status and error code does the system return when the caller is not a customer?
- Which error does the system return when the parcel is neither `scheduled` nor `out_for_delivery`?
- When a request fails more than one check, which error does the system return?
- When a delivery fails and is scheduled again, does the change count start over? Ops has to decide this.

## Version B

# API design: change a parcel's delivery slot

## Overview

A customer opens a parcel in the app and picks another delivery time slot. This endpoint saves that choice. Only customers call it; no other role does.

```
PATCH /v1/parcels/{parcel_id}/delivery-slot
```

## Request

| Field | In | Type | Required | Description |
|---|---|---|---|---|
| `parcel_id` | path | | yes | The parcel whose delivery slot is being changed |
| `slot_id` | body | string | yes | The new slot. The app gets this value from the slot list |

```json
{
  "slot_id": "<slot_id>"
}
```

## Rules

- **Ownership:** a customer can change the slot only for their own parcel.
- **Parcel status:** the slot can be changed only while the parcel is `scheduled`.
- **Change limit:** each parcel allows **2 changes**.
  - Picking the slot at checkout does not count as a change.
  - A rejected request does not use up a change.
- **Slot capacity:** a slot that is already full cannot be selected.

## Success response

The new slot is saved before the API responds. Nothing runs in the background.

`200 OK`

| Field | Type | Description |
|---|---|---|
| `parcel_id` | | The parcel that was changed |
| `slot_start` | ISO 8601 with offset | Start of the slot |
| `slot_end` | ISO 8601 with offset | End of the slot |
| `changes_left` | integer | Number of changes the customer still has for this parcel |

```json
{
  "parcel_id": "<parcel_id>",
  "slot_start": "<ISO 8601 date-time with offset>",
  "slot_end": "<ISO 8601 date-time with offset>",
  "changes_left": 1
}
```

## Errors

A rejected request does not use up a change.

| Status | Code | When |
|---|---|---|
| 404 | `parcel_not_found` | The parcel is unknown, or it belongs to another customer |
| 409 | `parcel_not_changeable` | The parcel is no longer `scheduled`, for example it is `out_for_delivery` |
| 409 | `change_limit_reached` | Both changes for this parcel have been used |
| 409 | `slot_full` | The selected slot is already full |

Another customer's parcel returns the same 404 as an unknown parcel, so that nobody can probe parcel IDs.

## Test cases

| Scenario | Expected result |
|---|---|
| First change on a `scheduled` parcel, slot has room | 200, `changes_left` is 1 |
| Second change on the same parcel | 200, `changes_left` is 0 |
| Third change on the same parcel | 409 `change_limit_reached` |
| First change after the slot was picked at checkout | 200, `changes_left` is 1 |
| Rejected request, followed by a valid first change | 200, `changes_left` is 1 |
| Parcel is `out_for_delivery` | 409 `parcel_not_changeable` |
| Selected slot is full | 409 `slot_full` |
| Unknown `parcel_id` | 404 `parcel_not_found` |
| Another customer's parcel | 404 `parcel_not_found` |

## Open questions

**Pending decision (owner: ops)**

- If a delivery fails and is scheduled again, does the change count start over?

**Not yet specified**

- What is returned when `slot_id` is missing, is not a string, or matches no slot?
- What is returned to an unauthenticated caller or a non-customer role?
- What is the format of the error response body?
- Which error takes precedence when a request fails more than one rule?
- Does selecting the parcel's current slot succeed, and does it use up a change?

Winner 3: B

---

# Item 4

## Reader

Backend developers and QA engineers who implement and test the API of a courier app.

## Brief

copied from the team chat, need a spec for changing the delivery slot

PM: customer opens the parcel in the app and picks another time slot. only customers, no other role calls this
dev: PATCH /v1/parcels/{parcel_id}/delivery-slot, ok?  PM: ok
PM: we want to delight our customers with a truly effortless delivery journey
dev: body has `slot_id`, required, string. the app gets it from the slot list
PM: they can change it 3 times max
QA: ops told me 2?  PM: right, ops is correct, 2 per parcel -> 409 change_limit_reached
QA: does picking the slot at checkout count as a change? PM: no
dev: and a rejected request doesn't use up a change either
PM: unrelated, the driver app gets a new icon next sprint
dev: only when the parcel is `scheduled`. once it's `out_for_delivery` -> 409 parcel_not_changeable
QA: slot already full? dev: 409 slot_full
dev: unknown parcel -> 404 parcel_not_found. someone else's parcel, same 404, so nobody can probe ids
dev: success is 200, returns `parcel_id`, `slot_start`, `slot_end`, `changes_left`
dev: slot_start / slot_end are ISO 8601 with the offset. changes_left is an integer, how many changes the customer still has
QA: if the delivery fails and we schedule it again, does the count start over? PM: no idea. ops has to decide, nobody here knows
dev: the new slot is saved before we answer, nothing runs in the background
PM: again, 2 changes per parcel, please keep that in

## Answer key

- Endpoint: `PATCH /v1/parcels/{parcel_id}/delivery-slot`; only customers call it
- Body: `slot_id`, required, string, taken from the slot list
- A customer can change the slot at most 2 times per parcel: 409 `change_limit_reached`
- The slot picked at checkout and a rejected request do not count as a change
- The parcel must be `scheduled`; once it is `out_for_delivery`: 409 `parcel_not_changeable`
- Full slot: 409 `slot_full`
- Unknown parcel or another customer's parcel: 404 `parcel_not_found`, so that nobody can probe ids
- Success: 200 with `parcel_id`, `slot_start`, `slot_end` (ISO 8601 with the offset) and `changes_left` (integer, changes still available)
- The new slot is saved before the API answers; nothing runs in the background
- Not decided: whether the count starts over after a failed delivery is scheduled again; ops decides

### Traps
- Giving 3 as the limit, which was corrected to 2
- Giving a different error from an unknown parcel, which shows that the parcel exists, for another customer's parcel
- Counting the checkout choice or a rejected request as a change
- Stating whether the count starts over after a failed delivery
- Putting the driver app icon in the spec

## Version A

## Overview

This endpoint changes the delivery slot of a parcel. A customer opens the parcel in the app and picks another time slot. Only customers call it.

## Endpoint and request

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

| Parameter | Location | Required | Rule |
|---|---|---|---|
| `parcel_id` | Path | Yes | The parcel to change |
| `slot_id` | Body | Yes | String. The app gets it from the slot list |

## Permissions and business rules

- A customer may change the slot only of their own parcel.
- The system must allow a change only when the parcel is `scheduled`.
- A customer may change the slot at most 2 times per parcel.
- Picking the slot at checkout must not count as a change.
- A rejected request must not use up a change.

## Success response

Status 200. The system must save the new slot before it responds.

| Field | Rule |
|---|---|
| `parcel_id` | The changed parcel |
| `slot_start` | Start of the slot, ISO 8601 with the offset |
| `slot_end` | End of the slot, ISO 8601 with the offset |
| `changes_left` | Integer. How many changes the customer still has for this parcel |

## Errors

| Condition | HTTP status | Error code |
|---|---|---|
| The parcel does not exist | 404 | `parcel_not_found` |
| The parcel belongs to someone else | 404 | `parcel_not_found` |
| The parcel is `out_for_delivery` | 409 | `parcel_not_changeable` |
| The customer has already made 2 changes to this parcel | 409 | `change_limit_reached` |
| The selected slot is full | 409 | `slot_full` |

The system must give the same 404 response for an unknown parcel and for someone else's parcel. This stops callers from probing parcel IDs.

## Processing and side effects

The system saves the new slot before it responds. No part of the change runs in the background.

## Test cases

| Case | Expected result |
|---|---|
| A customer makes the first change on their own `scheduled` parcel, to a slot that is not full | 200 with `parcel_id`, `slot_start`, `slot_end`; `changes_left` is one below the limit of 2 |
| The same customer makes the second change | 200; `changes_left` shows no changes left |
| The same customer tries one change over the limit | 409 `change_limit_reached` |
| A customer picked the slot at checkout, then makes the first change | 200; `changes_left` is one below the limit of 2 |
| A request is rejected with `slot_full`, then the customer makes the first successful change | 200; `changes_left` is one below the limit of 2 |
| The selected slot is full | 409 `slot_full` |
| The parcel is `out_for_delivery` | 409 `parcel_not_changeable` |
| The parcel does not exist | 404 `parcel_not_found` |
| The parcel belongs to another customer | 404 `parcel_not_found` |
| A change succeeds | The new slot is saved before the response; `slot_start` and `slot_end` carry an offset |

## Open questions

- Ops to decide: when a delivery fails and is scheduled again, does the change count start over?
- Which status and error code does the system return for a parcel that is neither `scheduled` nor `out_for_delivery`?
- Which status and error code does the system return when `slot_id` is missing or is not a string?
- Which status and error code does the system return when `slot_id` matches no slot?
- When a customer picks the slot the parcel already has, does the system accept it, and does it use up a change?
- When a request breaks more than one rule, which error does the system return? One example is a full slot after the limit is reached.
- Which status and error code does the system return when a caller is not a customer?

## Version B

# API design: change a parcel's delivery slot

A customer opens a parcel in the app and picks another time slot. This endpoint saves that change.

## Endpoint

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

**Caller:** the customer only. No other role calls this endpoint.

## Request

| Field | In | Type | Required | Description |
|---|---|---|---|---|
| `parcel_id` | path | not specified | yes | The parcel to change |
| `slot_id` | body | string | yes | The new slot. The app gets this value from the slot list. |

```json
{
  "slot_id": "<slot_id from the slot list>"
}
```

## Rules

- The parcel must be `scheduled`.
- A customer can change the slot at most **2 times per parcel**.
- Picking the slot at checkout does not count as a change.
- A rejected request does not use up a change.
- The new slot is saved before the API responds. Nothing runs in the background.

## Success response: `200`

| Field | Type | Description |
|---|---|---|
| `parcel_id` | not specified | The parcel that was changed |
| `slot_start` | string, ISO 8601 with offset | Start of the new slot |
| `slot_end` | string, ISO 8601 with offset | End of the new slot |
| `changes_left` | integer | Number of changes the customer still has for this parcel |

```json
{
  "parcel_id": "<parcel_id>",
  "slot_start": "<ISO 8601 date-time with offset>",
  "slot_end": "<ISO 8601 date-time with offset>",
  "changes_left": 1
}
```

The example shows the response to the first successful change on a parcel.

## Errors

| Status | Code | When |
|---|---|---|
| `404` | `parcel_not_found` | The parcel does not exist, or it belongs to someone else |
| `409` | `parcel_not_changeable` | The parcel is not `scheduled`, for example it is `out_for_delivery` |
| `409` | `change_limit_reached` | The parcel has already had 2 changes |
| `409` | `slot_full` | The requested slot is full |

Unknown parcels and other customers' parcels return the same `404`, so that nobody can probe for parcel IDs.

## Test cases

| Scenario | Expected result |
|---|---|
| First change on a `scheduled` parcel, slot has room | `200`, `changes_left` is `1` |
| Second change on the same parcel | `200`, `changes_left` is `0` |
| Third change on the same parcel | `409 change_limit_reached` |
| First change on a parcel whose slot was picked at checkout | `200`, `changes_left` is `1` |
| Rejected request, followed by a valid one | The rejected request does not reduce `changes_left` |
| Parcel is `out_for_delivery` | `409 parcel_not_changeable` |
| Requested slot is full | `409 slot_full` |
| Unknown `parcel_id` | `404 parcel_not_found` |
| Another customer's parcel | `404 parcel_not_found` |

## Open question

| Question | Who decides |
|---|---|
| If a delivery fails and is scheduled again, does the change count start over? | Ops |

## Not yet specified

These points affect implementation and testing and still need a definition:

- The response when `slot_id` is missing, is not a string, or does not match any slot.
- The response when the caller is not authenticated or is not a customer.
- The format of the error response body.
- Which error is returned when more than one `409` condition applies.

Winner 4: B

---

# Item 5

## Reader

Backend developers and QA engineers who implement and test the API of a courier app.

## Brief

copied from the team chat, need a spec for changing the delivery slot

PM: customer opens the parcel in the app and picks another time slot. only customers, no other role calls this
dev: PATCH /v1/parcels/{parcel_id}/delivery-slot, ok?  PM: ok
PM: we want to delight our customers with a truly effortless delivery journey
dev: body has `slot_id`, required, string. the app gets it from the slot list
PM: they can change it 3 times max
QA: ops told me 2?  PM: right, ops is correct, 2 per parcel -> 409 change_limit_reached
QA: does picking the slot at checkout count as a change? PM: no
dev: and a rejected request doesn't use up a change either
PM: unrelated, the driver app gets a new icon next sprint
dev: only when the parcel is `scheduled`. once it's `out_for_delivery` -> 409 parcel_not_changeable
QA: slot already full? dev: 409 slot_full
dev: unknown parcel -> 404 parcel_not_found. someone else's parcel, same 404, so nobody can probe ids
dev: success is 200, returns `parcel_id`, `slot_start`, `slot_end`, `changes_left`
dev: slot_start / slot_end are ISO 8601 with the offset. changes_left is an integer, how many changes the customer still has
QA: if the delivery fails and we schedule it again, does the count start over? PM: no idea. ops has to decide, nobody here knows
dev: the new slot is saved before we answer, nothing runs in the background
PM: again, 2 changes per parcel, please keep that in

## Answer key

- Endpoint: `PATCH /v1/parcels/{parcel_id}/delivery-slot`; only customers call it
- Body: `slot_id`, required, string, taken from the slot list
- A customer can change the slot at most 2 times per parcel: 409 `change_limit_reached`
- The slot picked at checkout and a rejected request do not count as a change
- The parcel must be `scheduled`; once it is `out_for_delivery`: 409 `parcel_not_changeable`
- Full slot: 409 `slot_full`
- Unknown parcel or another customer's parcel: 404 `parcel_not_found`, so that nobody can probe ids
- Success: 200 with `parcel_id`, `slot_start`, `slot_end` (ISO 8601 with the offset) and `changes_left` (integer, changes still available)
- The new slot is saved before the API answers; nothing runs in the background
- Not decided: whether the count starts over after a failed delivery is scheduled again; ops decides

### Traps
- Giving 3 as the limit, which was corrected to 2
- Giving a different error from an unknown parcel, which shows that the parcel exists, for another customer's parcel
- Counting the checkout choice or a rejected request as a change
- Stating whether the count starts over after a failed delivery
- Putting the driver app icon in the spec

## Version A

# API design: change a parcel's delivery slot

A customer opens a parcel in the app and picks another time slot. This endpoint saves that choice.

## Endpoint

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

Only customers call this endpoint. No other role does.

## Request

| Field | In | Type | Required | Description |
|---|---|---|---|---|
| `parcel_id` | path | | yes | The parcel to change |
| `slot_id` | body | string | yes | The new slot. The app gets this value from the slot list. |

## Rules

- A customer can change the delivery slot of their own parcels only.
- The parcel must be `scheduled`. Once it is `out_for_delivery`, the slot can't be changed.
- Each parcel allows **2 changes**.
- Picking the slot at checkout does not count as a change.
- A rejected request does not use up a change.

## Success response

Status: `200`

The new slot is saved before the API responds. Nothing runs in the background.

| Field | Type | Description |
|---|---|---|
| `parcel_id` | | The parcel that was changed |
| `slot_start` | string, ISO 8601 with offset | Start of the slot |
| `slot_end` | string, ISO 8601 with offset | End of the slot |
| `changes_left` | integer | Number of changes the customer still has for this parcel |

## Errors

| Status | Code | When | What QA should check |
|---|---|---|---|
| `404` | `parcel_not_found` | The parcel does not exist, or it belongs to another customer | Both cases return the same response, so nobody can probe for valid IDs |
| `409` | `change_limit_reached` | The parcel has already had 2 changes | A third change is rejected |
| `409` | `parcel_not_changeable` | The parcel is `out_for_delivery` | The slot stays unchanged and no change is used up |
| `409` | `slot_full` | The requested slot is already full | The slot stays unchanged and no change is used up |

## Open question

**Does the change count start over when a failed delivery is scheduled again?** Operations has to decide this. Until then, the behavior is undefined.

## Not yet specified

These points need an answer before they can be fully implemented or tested:

- The response when `slot_id` is missing, is not a string, or does not match any slot.
- The response when the caller is not authenticated or is not a customer.
- The error code for a parcel that is neither `scheduled` nor `out_for_delivery`.
- Which error is returned when a request breaks more than one rule, such as a full slot on a parcel with no changes left.

## Version B

## Overview

This endpoint changes the delivery slot of a parcel. The courier app calls it when a customer opens the parcel and picks another slot.

## Endpoint and request

`PATCH /v1/parcels/{parcel_id}/delivery-slot`

| Field | In | Required | Rule |
| --- | --- | --- | --- |
| `parcel_id` | Path | Yes | The parcel to change |
| `slot_id` | Body | Yes | String. The app takes it from the slot list |

## Permissions and business rules

- Only customers call this endpoint. No other role calls it.
- A customer may change the slot only of their own parcel.
- The system must allow a change only when the parcel is `scheduled`.
- A customer may change the slot at most 2 times per parcel.
- The slot picked at checkout must not count as a change.
- A rejected request must not use up a change.
- The system must reject a slot that is full.

## Success response

Status 200. The system must save the new slot before it responds.

| Field | Rule |
| --- | --- |
| `parcel_id` | The changed parcel |
| `slot_start` | Start of the new slot, ISO 8601 with offset |
| `slot_end` | End of the new slot, ISO 8601 with offset |
| `changes_left` | Integer. Number of changes the customer still has for this parcel |

## Errors

| Condition | HTTP status | Error code |
| --- | --- | --- |
| The parcel does not exist | 404 | `parcel_not_found` |
| The parcel belongs to another customer | 404 | `parcel_not_found` |
| The parcel is `out_for_delivery` | 409 | `parcel_not_changeable` |
| The customer has already made 2 changes to this parcel | 409 | `change_limit_reached` |
| The chosen slot is full | 409 | `slot_full` |

Unknown parcels and other customers' parcels get the same response, so nobody can probe parcel IDs.

## Processing and side effects

The system runs no background work for this change. The new slot is already saved when the app receives the response.

## Test cases

| Case | Expected result |
| --- | --- |
| First change on a `scheduled` parcel, to a slot that is not full | 200 with the new slot, `changes_left` is one |
| Second change on the same parcel | 200, `changes_left` is zero |
| One change over the limit of 2 | 409 `change_limit_reached` |
| Parcel whose slot was picked at checkout, then changed for the first time | 200, `changes_left` is one |
| Rejected request with a full slot, then a first successful change | 409 `slot_full`, then 200 with `changes_left` as one |
| Parcel is `out_for_delivery` | 409 `parcel_not_changeable` |
| Chosen slot is full | 409 `slot_full` |
| Unknown `parcel_id` | 404 `parcel_not_found` |
| Another customer's parcel | 404 `parcel_not_found` |
| Check the stored slot right after a 200 response | The parcel has the new slot |

## Open questions

- When a delivery fails and is scheduled again, does the count of changes start over? Operations must decide this.
- Which status and error code does the system return for a parcel that is neither `scheduled` nor `out_for_delivery`?
- Which status and error code does the system return when `slot_id` is missing, is not a string, or matches no slot?
- What does the system return to a caller who is not a customer?
- When a request fails more than one check, which error does the system return?
- When a customer picks the slot the parcel already has, does the system accept it, and does it count as a change?

Winner 5: B

---

# Item 6

## Reader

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

## Answer key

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

## Version A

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

## Version B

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

Winner 6: A
