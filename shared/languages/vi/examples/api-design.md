# Ví dụ tiếng Việt: API design

Câu chuyện và con số trong các ví dụ chỉ để minh họa, không phải sự thật.

Mẫu riêng cho tiếng Việt. Cấu trúc nằm trong phần loại văn bản của `SKILL.md`, ngưỡng nằm trong `profile.json`.

## Bad → good pairs

### 1. Hiệu năng mơ hồ

**Bad:** API trả kết quả một cách nhanh chóng.
**Good:** API phải trả lời trong ≤ 500 ms ở P95. (Nếu chưa có số, hỏi trong mục câu hỏi còn mở: "Ngưỡng P95 cho API này là bao nhiêu?")

### 2. Xử lý lỗi mơ hồ

**Bad:** Hệ thống xử lý lỗi một cách phù hợp khi sản phẩm hết hàng.
**Good:** Khi một sản phẩm hết hàng, hệ thống trả 409 với mã `OUT_OF_STOCK` và không tạo đơn hàng.

### 3. Phân quyền mơ hồ

**Bad:** Chỉ người dùng có quyền thích hợp mới được thực hiện thao tác này.
**Good:** Chỉ role `admin` và `staff` được gọi API này. Role khác nhận 403.

### 4. Bảo mật mơ hồ

**Bad:** Dữ liệu được lưu trữ một cách an toàn.
**Good:** Mật khẩu lưu dạng hash bcrypt. Hệ thống không được lưu mật khẩu gốc.

### 5. Quy trình bằng văn xuôi

**Bad:** Đầu tiên hệ thống sẽ tiến hành kiểm tra xem giỏ hàng có rỗng hay không, sau đó nếu không rỗng thì sẽ kiểm tra tồn kho của từng sản phẩm và nếu đủ thì tạo đơn hàng rồi xóa giỏ hàng.
**Good:**
1. Hệ thống kiểm tra giỏ hàng không rỗng.
2. Hệ thống kiểm tra tồn kho từng dòng.
3. Hệ thống tạo đơn hàng, trạng thái `PENDING`.
4. Hệ thống xóa giỏ hàng.

### 6. Thử lại mơ hồ

**Bad:** Nếu cần thì hệ thống sẽ thử lại.
**Good:** Khi gọi dịch vụ thanh toán thất bại, hệ thống thử lại tối đa 3 lần, cách nhau 2 giây. Quá 3 lần, hệ thống trả 503.
(Nếu nguồn không nêu số lần, hỏi: "Hệ thống thử lại mấy lần, cách nhau bao lâu?")

### 7. Đầu vào bằng văn xuôi

**Bad:** API nhận vào các thông tin cần thiết như mã giỏ hàng, phương thức thanh toán và ghi chú nếu có.
**Good:**

| Trường | Bắt buộc | Quy tắc |
|---|---|---|
| `cart_id` | Có | Giỏ phải thuộc người gọi |
| `payment_method` | Có | `card` hoặc `cod` |
| `note` | Không | Tối đa 200 ký tự |

### 8. "v.v."

**Bad:** Trạng thái đơn hàng gồm PENDING, PAID, v.v.
**Good:** Trạng thái đơn hàng gồm `PENDING`, `PAID`, `SHIPPED`, `CANCELLED`. Nếu nguồn chưa đủ, hỏi: "Danh sách đầy đủ các trạng thái là gì?"

### 9. Thuật ngữ không nhất quán

**Bad:** Khi người dùng tạo order, hệ thống lưu đơn đặt hàng vào bảng orders.
**Good:** Khi người dùng tạo đơn hàng, hệ thống lưu đơn hàng vào bảng `orders`.
**Convention:** "đơn hàng" trong văn bản, `orders` trong tên bảng. Không dùng "order" hay "đơn đặt hàng" cho cùng một khái niệm.

### 10. Mô tả điều kiện

**Bad:** Trong trường hợp mà người dùng chưa đăng nhập thì sẽ không được phép truy cập.
**Good:** Khi request không có token hợp lệ, hệ thống phải trả 401.

### 11. Quy tắc không có test case

(Brief nêu: `note` tối đa 200 ký tự, dài hơn thì trả 422 `NOTE_TOO_LONG`.)

**Bad:** Bảng lỗi có dòng 422 `NOTE_TOO_LONG`. Spec không có test case nào cho dòng này.
**Good:** Test case: "`note` dài đúng 200 ký tự: 201" và "`note` dài hơn giới hạn một ký tự: 422 `NOTE_TOO_LONG`".
**Fault:** QA phải tự suy ra trường hợp từ quy tắc, và dễ bỏ sót đúng mức giới hạn.
**Fix:** Mỗi giới hạn có hai trường hợp: đúng mức giới hạn, và giá trị gần nhất vượt giới hạn.

### 12. Test case không dựa trên quy tắc nào

(Brief không nói điều gì xảy ra khi hai người đặt cùng một khung giờ vào cùng một lúc.)

**Bad:** Test case: "Hai người đặt cùng khung giờ cùng lúc: người đầu nhận 201, người sau nhận 409."
**Good:** Câu hỏi còn mở: "Khi hai người đặt cùng khung giờ vào cùng một lúc, ai được giữ phòng?"
**Fault:** Test case nêu một quy tắc chưa ai quyết.
**Fix:** Chuyển kết quả chưa chốt thành câu hỏi còn mở.

### 13. "Giống các API cùng nhóm"

**Bad:** Lỗi: giống các endpoint phòng họp khác.
**Good:** Liệt kê mọi lỗi của endpoint này trong bảng riêng. Khi chỉ thiếu mã của một lỗi đã biết, ghi `TBD-1` vào ô đó và thêm `- TBD-1: <câu hỏi>`.
**Fault:** Người đọc không thể kiểm tra endpoint một mình.
**Fix:** Ghi quy tắc ngay tại đây, hoặc đặt một câu hỏi còn mở.

### 14. Hai phép kiểm tra cùng thất bại

**Bad:** Hệ thống kiểm tra trùng lịch, giờ mở cửa và hạn mức khi tạo lượt đặt.
**Good:** Hệ thống kiểm tra giờ mở cửa, rồi trùng lịch, rồi hạn mức trong ngày. Khi hai phép kiểm tra cùng thất bại, phép đứng trước quyết định lỗi.
**Fault:** Người đọc không biết lỗi nào được trả khi hai phép kiểm tra cùng thất bại.
**Fix:** Ghi thứ tự và lỗi được ưu tiên. Khi nguồn không nêu thứ tự, hỏi: "Hệ thống trả lỗi nào khi hai phép kiểm tra cùng thất bại?"

### 15. Danh sách rỗng không có quy tắc

**Bad:** API trả các lượt đặt của một phòng.
**Good:** API trả các lượt đặt của một phòng. Khi phòng chưa có lượt nào, API trả 200 với `items` là mảng rỗng.
**Fault:** QA không biết kết quả rỗng là 200 hay 404.
**Fix:** Viết trường hợp rỗng thành một câu riêng, kèm mã HTTP.

### 16. Xử lý có bước và sơ đồ

**Bad:** Chỉ có sơ đồ, không có bước đánh số. Hoặc chỉ có bước, trong luồng có ba nhánh.
**Good:** Bước đánh số trước, rồi một khối Mermaid cho cùng thứ tự:

````markdown
1. Hệ thống tạo `reservation_id`.
2. Hệ thống tính `ends_at` từ `starts_at` và `minutes`.
3. Hệ thống lưu lượt đặt với trạng thái `CONFIRMED`.

```mermaid
sequenceDiagram
    Client->>API: POST /v1/reservations
    API->>API: tạo id và tính giờ kết thúc
    API->>DB: lưu lượt đặt
    API-->>Client: phản hồi
```
````

**Fault:** Sơ đồ chứa hành vi mà các bước không nêu.
**Fix:** Các bước giữ quy tắc. Sơ đồ chỉ cho thấy thứ tự.

### 17. Kiểu dữ liệu không ai nêu

(Brief cho path `/v1/rooms/{room_id}` và không nêu kiểu của `room_id`.)

**Bad:** `room_id` (string, trong path): phòng cần đọc.
**Good:** `room_id` (trong path): phòng cần đọc.
**Fault:** Vị trí trong URL không cho biết kiểu. ID có thể là integer hoặc uuid.
**Fix:** Chỉ ghi kiểu khi nguồn có nêu.

### 18. Hỏi điều quy tắc đã trả lời

(Brief nêu: `date` phải là ngày ở tương lai, và thiếu `date` chưa có mã lỗi.)

**Bad:** Ngày có phải ở tương lai không?
**Good:** Hệ thống trả mã HTTP và mã lỗi nào khi thiếu `date`?
**Fault:** Câu hỏi lặp lại quy tắc đã nêu và bỏ qua quyết định còn thiếu.
**Fix:** Hỏi quyết định còn thiếu, ở đây là lỗi khi thiếu `date`.

### 19. Dấu mà người đọc phải tra

**Bad:** Sau khi lưu một lượt đặt, hệ thống gửi `TBD-2` cho chủ lượt đặt trong vòng `TBD-3`.
**Good:** Sau khi lưu một lượt đặt, hệ thống báo cho chủ lượt đặt. Câu hỏi còn mở: "Hệ thống báo bằng cách nào, và trong bao lâu?"
**Fault:** Người đọc phải tra danh sách mới hiểu được câu.
**Fix:** Nêu điều đã biết, phần còn lại hỏi bằng lời thường. Chỉ dùng `TBD-1` cho ô bảng mà thiếu nó thì không triển khai được.

### 20. Quy tắc tốc độ không có số

(Nguồn chỉ nói API trả kết quả nhanh, không nêu thời hạn.)

**Bad:** API phải trả lời trong ≤ 500 ms ở P95.
**Good:** Câu hỏi còn mở: "Thời hạn trả lời của API là bao lâu?"
**Fault:** Con số 500 ms không có trong nguồn.
**Fix:** Hỏi thời hạn. Không tự ghi con số.

## Mẫu API điền hoàn chỉnh

Khuôn tham khảo. Cấu trúc nằm trong phần `api-design` của `SKILL.md`.

````markdown
## Tổng quan

Tạo lượt đặt cho một phòng họp. Web app đặt phòng gọi endpoint này.

## Endpoint và request

`POST /v1/reservations`

| Trường | Kiểu | Bắt buộc | Quy tắc |
|---|---|---|---|
| `room_id` | uuid | Có | Phòng muốn đặt |
| `starts_at` | datetime | Có | Giờ bắt đầu phải ở tương lai |
| `minutes` | integer | Có | 30 đến 240, bước 30 |
| `note` | string | Không | Tối đa 200 ký tự |

```json
{"room_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7", "starts_at": "2026-12-01T09:00:00Z", "minutes": 60}
```

## Quyền và quy tắc nghiệp vụ

- Chỉ role `admin` và `staff` được tạo lượt đặt.
- Khung giờ phải nằm trong giờ mở cửa.
- Hai lượt đặt của cùng một phòng không được trùng giờ.

## Phản hồi khi thành công

Status 201. Lượt đặt có trạng thái `CONFIRMED`.

```json
{"reservation_id": "rv-88", "status": "CONFIRMED", "ends_at": "2026-12-01T10:00:00Z"}
```

## Lỗi

| Điều kiện | Mã HTTP | Mã lỗi |
|---|---|---|
| `minutes` sai quy tắc | 400 | `INVALID_MINUTES` |
| Khung giờ nằm ngoài giờ mở cửa | 400 | `OUTSIDE_HOURS` |
| Giờ bắt đầu ở quá khứ | 400 | `TBD-1` |
| Người gọi có role khác | 403 | `FORBIDDEN` |
| Một lượt đặt khác trùng khung giờ | 409 | `ROOM_TAKEN` |

Hệ thống kiểm tra giờ mở cửa trước, rồi mới kiểm tra trùng giờ. Khi cả hai cùng sai, hệ thống trả `OUTSIDE_HOURS`.

## Xử lý và tác dụng phụ

Hệ thống ghi một bản ghi audit cho mỗi lượt đặt được lưu.

## Test case

| Trường hợp | Kết quả mong đợi |
|---|---|
| `staff` đặt một khung giờ trống trong 30 phút | 201, trạng thái `CONFIRMED` |
| `admin` đặt một khung giờ trống trong 240 phút | 201, trạng thái `CONFIRMED` |
| `minutes` lớn hơn 240 đúng một bước | 400 `INVALID_MINUTES` |
| `minutes` nhỏ hơn 30 đúng một bước | 400 `INVALID_MINUTES` |
| `note` dài đúng 200 ký tự | 201 |
| Người gọi có role khác `admin` và `staff` | 403 `FORBIDDEN` |
| Khung giờ trùng với một lượt đặt khác | 409 `ROOM_TAKEN` |
| Khung giờ ngoài giờ mở cửa và trùng với lượt đặt khác | 400 `OUTSIDE_HOURS` |

## Câu hỏi còn mở

- `TBD-1`: hệ thống trả mã lỗi nào khi giờ bắt đầu ở quá khứ?
- Hệ thống trả mã HTTP và mã lỗi nào khi `note` dài hơn 200 ký tự?
- Một lượt đặt có được bắt đầu đúng phút mà lượt khác kết thúc không?
- Người gọi được đặt trước tối đa bao nhiêu ngày?
````

## Mẫu của bạn (thêm vào đây)

<!-- Dán một API bạn đã điền chuẩn. AI học từ đây tốt hơn học từ mọi lời mô tả. -->
