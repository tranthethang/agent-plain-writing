# Ví dụ tiếng Việt: user guide

Mẫu riêng cho tiếng Việt. Cấu trúc nằm trong phần loại văn bản của `SKILL.md`, ngưỡng nằm trong `profile.json`.

## Cách thay thuật ngữ

| Thuật ngữ | Nói cho người dùng |
|---|---|
| cache | dữ liệu lưu tạm |
| token | mã đăng nhập |
| API key | mã kết nối |
| đồng bộ | tự cập nhật giống nhau trên mọi thiết bị |
| xác thực | đăng nhập, xác nhận bạn là ai |
| xác thực hai lớp | bước xác nhận thêm bằng mã gửi về điện thoại |
| phiên đăng nhập hết hạn | app yêu cầu đăng nhập lại |
| backup | bản sao lưu |
| restore | khôi phục từ bản sao lưu |
| cấu hình | cài đặt |
| firmware | phần mềm bên trong thiết bị |
| server | máy chủ, hoặc bỏ qua nếu không cần |
| log | nhật ký hoạt động |

Nếu một thuật ngữ **xuất hiện trên màn hình** (ví dụ nút "Token"), dùng đúng chữ đó, kèm giải thích một lần.

## Cặp xấu → tốt

### 1. Bước dồn nhiều hành động

**Bad:** Bạn hãy truy cập vào phần cài đặt, sau đó tìm đến mục tài khoản và tiến hành thay đổi mật khẩu bằng cách nhập mật khẩu cũ và mật khẩu mới.
**Good:**
1. Bấm **Cài đặt**.
2. Chọn **Tài khoản**.
3. Bấm **Đổi mật khẩu**.
4. Nhập mật khẩu cũ, rồi nhập mật khẩu mới.
5. Bấm **Lưu**. Bạn sẽ thấy dòng "Đã đổi mật khẩu".

### 2. Cơ chế → kết quả

**Bad:** Ứng dụng sử dụng cơ chế đồng bộ nền để tự động cập nhật dữ liệu giữa các thiết bị thông qua máy chủ đám mây.
**Good:** Bạn sửa trên điện thoại, máy tính tự cập nhật theo. Bạn không cần làm gì thêm.

### 3. Thuật ngữ

**Bad:** Nếu token hết hạn, bạn cần xác thực lại.
**Good:** Nếu app báo phiên đăng nhập hết hạn, hãy đăng nhập lại.

### 4. Cảnh báo

**Bad:**
1. Mở album.

Lưu ý rằng việc xóa album có thể dẫn đến tình trạng không thể khôi phục được trong một số trường hợp. Bạn cũng cần lưu ý về ảnh hưởng của việc tắt sao lưu.

2. Bấm **Xóa album**.
3. Tắt **Sao lưu**.

**Good:**
1. Mở album.
2. Album đã xóa không lấy lại được. Bấm **Xóa album**.
3. Tắt **Sao lưu**. Từ lúc đó, ảnh mới chỉ nằm trong điện thoại của bạn.

**Fault:** Đoạn văn cắt đôi danh sách, và người đọc thấy rủi ro ở xa bước cần làm.
**Fix:** Khi thao tác không hoàn tác được, mở đầu bước bằng lời cảnh báo. Hệ quả khác thì đặt sau hành động.

### 5. Xử lý lỗi

**Bad:** Trong trường hợp xảy ra lỗi, vui lòng kiểm tra kết nối mạng hoặc liên hệ bộ phận hỗ trợ kỹ thuật để được trợ giúp.
**Good:**

```markdown
### Ứng dụng báo "Không thể kết nối"

Có thể điện thoại của bạn đã mất Wi-Fi.

1. Mở **Cài đặt** trên điện thoại.
2. Bấm **Wi-Fi**.
3. Chọn mạng Wi-Fi nhà bạn.
4. Quay lại ứng dụng và bấm **Thử lại**.
```

**Fault:** Người đọc không biết đây là thông báo nào, vì sao nó hiện ra và sửa thế nào.
**Fix:** Ghi đúng thông báo, nêu nguyên nhân thường gặp có trong brief, và viết đủ các bước sửa.

### 6. Mô tả tính năng bằng tính từ

**Bad:** Tính năng báo cáo cung cấp nhiều tùy chọn đa dạng giúp người dùng phân tích dữ liệu một cách toàn diện.
**Good:** Dùng **Báo cáo** để xem tháng này bạn bán được bao nhiêu.

### 7. Dịch toàn bộ cơ chế (lỗi hay gặp)

**Bad:** Khi bạn bấm Gửi, yêu cầu sẽ được đưa vào hàng đợi xử lý. Một tiến trình nền sẽ lấy yêu cầu ra, kiểm tra dữ liệu, rồi ghi vào cơ sở dữ liệu. Sau đó hệ thống thông báo kết quả cho bạn qua email.
**Good:** Bấm **Gửi**. Vài phút sau, bạn nhận được email báo kết quả.
**Quy tắc:** Hỏi "người dùng cần biết điều này để làm gì?". Nếu không để làm gì, bỏ.

### 8. Tên nút sai

**Bad:** Bấm nút xác nhận để lưu thay đổi.
**Good:** Bấm **Lưu**.

### 9. Điều kiện trước

**Bad:** Trước khi tiến hành thao tác, bạn cần đảm bảo rằng mình đã được cấp các quyền hạn cần thiết.
**Good:** Bạn cần là **Quản trị viên**. Nếu không thấy nút **Thêm**, hãy nhờ quản trị viên cấp quyền.

### 10. Mục tiêu

**Bad:** Hướng dẫn này nhằm cung cấp cho người dùng những thông tin cần thiết để có thể sử dụng chức năng xuất báo cáo.
**Good:** Hướng dẫn này giúp bạn xuất báo cáo ra file Excel.

### 11. Gán hành động cho giao diện

**Bad:** Trang cài đặt quyết định những thông báo bạn sẽ nhận.
**Good:** Chọn thông báo muốn nhận tại trang **Cài đặt**.

## Mẫu hướng dẫn hoàn chỉnh

```markdown
# Tạo bản đồ nhà cho robot hút bụi Moppi

Dùng khi robot còn mới hoặc bạn vừa chuyển nhà. Sau đó robot có thể dọn riêng từng phòng.

## Chuẩn bị
- Robot đang ở trên đế sạc và đã đầy pin.
- Sàn nhà không còn dây điện và đồ chơi.

## Các bước
1. Mở ứng dụng **Moppi**.
2. Bấm vào robot của bạn.
3. Bấm **Bản đồ**.
4. Bấm **Bản đồ mới**.
5. Mở cửa tất cả các phòng. Phòng đóng cửa sẽ không có trên bản đồ.
6. Bấm **Bắt đầu**.
7. Chờ tới khi ứng dụng hiện "Bản đồ đã xong".
8. Bấm **Đặt tên phòng**.
9. Bấm vào một phòng trên bản đồ.
10. Gõ tên phòng.
11. Lặp lại bước 9 và 10 cho từng phòng còn lại.
12. Bấm **Lưu**. Bản đồ hiện ở mục **Bản đồ của tôi**.

## Nếu gặp lỗi

### Ứng dụng báo "Robot không ở trên đế"

Robot chỉ bắt đầu vẽ bản đồ được từ đế sạc. Có thể ai đó đã dời nó đi.

Đặt robot lại lên đế và chờ đèn xanh sáng. Sau đó bấm **Bắt đầu** lần nữa.

### Bản đồ thiếu một phòng

Có thể cửa phòng đó đang đóng lúc robot đi qua.

1. Mở cửa phòng bị thiếu.
2. Đặt robot lại lên đế sạc.
3. Bấm **Bản đồ**, rồi bấm vào bản đồ mới.
4. Bấm **Thêm phòng**. Robot sẽ đi lần nữa và thêm phòng đó vào.
```

## Mẫu của bạn (thêm vào đây)

<!-- Dán một hướng dẫn bạn đã viết tốt, và các câu AI dịch dài dòng kèm bản bạn rút gọn. -->
