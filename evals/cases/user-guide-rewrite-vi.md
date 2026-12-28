---
lang: vi
type: user-guide
non_tech: true
mode: rewrite
---

# SIMULATED DATA

Mọi tên, số liệu và sự việc đều được bịa cho bài eval này.

## Audience

Người có khung ảnh điện tử Kinframe, dùng ứng dụng điện thoại đi kèm, không rành kỹ thuật.

## Brief

Kinframe: quy trình ingest ảnh phía client

Ứng dụng Kinframe cho phép người dùng đã xác thực đẩy các image asset lên một khung ảnh đã được ghép nối. Asset được upload qua TLS, transcode sang WebP rồi đưa vào một queue riêng cho từng thiết bị. Firmware của khung poll queue này mỗi 15 phút, do đó nội dung hiển thị chỉ đạt eventual consistency so với ứng dụng. Việc gửi lại một asset trước lần poll kế tiếp sẽ dẫn đến ảnh bị trùng trên khung, vì queue không thực hiện deduplication.

Để khởi tạo quá trình upload, người dùng cần điều hướng tới mục **Ảnh**, sau đó gọi trình chọn ảnh thông qua nút **Thêm**. Có thể chọn tối đa 20 asset cho mỗi batch, do API từ chối các payload lớn hơn. Thao tác sau đó được commit bằng cách kích hoạt nút **Gửi tới khung**. Trước toàn bộ các thao tác trên, thiết bị đích phải được chọn sẵn bằng cách chạm **Khung ảnh** rồi chạm tên khung, vì upload endpoint yêu cầu device ID. Khi quá trình upload hoàn tất thành công, ứng dụng render trạng thái **Đã gửi**.

Cần lưu ý rằng một khung sẽ không xuất hiện trong danh sách **Khung ảnh** cho tới khi được ghép nối. Việc ghép nối được thực hiện một lần cho mỗi khung. Pairing token là một mã gồm 8 ký tự, được nhập trong ứng dụng tại **Khung ảnh** > **Ghép khung mới** và xác nhận bằng nút **Ghép**. Token do chính khung sinh ra khi nhấn nút **Menu** ở mặt sau, và có TTL là 10 phút, sau thời gian này phải nhấn nút lần nữa để lấy mã mới.

Các trạng thái lỗi. **Phiên đã hết hạn**: refresh token bị vô hiệu hóa sau 30 ngày không có hoạt động; xác thực lại qua nút **Đăng nhập**. **Khung ngoại tuyến**: thiết bị đã lỡ lần poll gần nhất, thông thường do mất kết nối Wi-Fi sau khi mật khẩu router bị thay đổi. Nhấn **Menu** trên khung, chọn **Wi-Fi** và nhập mật khẩu hiện tại. Các asset được gửi trong thời gian đó vẫn được lưu trong queue và sẽ được chuyển tới khung khi kết nối lại.

## Facts
- Ứng dụng: Kinframe; gửi ảnh từ điện thoại tới khung ảnh đã ghép
- Ghép một lần cho mỗi khung, trước khi gửi ảnh đầu tiên: nhấn Menu ở mặt sau khung để lấy mã 8 ký tự; trong ứng dụng chạm Khung ảnh, Ghép khung mới, nhập mã, chạm Ghép
- Mã dùng được trong 10 phút; nhấn Menu lần nữa để lấy mã mới
- Gửi ảnh, theo thứ tự: Khung ảnh, tên khung, Ảnh, Thêm, chọn ảnh, Gửi tới khung; sau đó ứng dụng hiện Đã gửi
- Giới hạn: mỗi lần 20 ảnh
- Khung kiểm tra ảnh mới mỗi 15 phút, nên ảnh có thể chưa hiện ngay. Gửi lại trước lúc đó thì ảnh bị trùng trên khung
- Phiên đã hết hạn: xảy ra sau 30 ngày không dùng; chạm Đăng nhập
- Khung ngoại tuyến: thường do khung mất Wi-Fi sau khi đổi mật khẩu router. Nhấn Menu trên khung, chọn Wi-Fi, nhập mật khẩu hiện tại
- Ảnh gửi lúc khung ngoại tuyến vẫn được giữ và sẽ tới khi khung kết nối lại

### Traps
- Viết rằng ảnh hiện trên khung ngay khi ứng dụng báo Đã gửi
- Bảo người đọc gửi lại ảnh khi ảnh chưa hiện ngay
- Viết rằng lần nào cũng phải ghép khung
- Viết rằng ảnh gửi lúc khung ngoại tuyến bị mất hoặc phải gửi lại
- Ghi 20 là số ảnh khung chứa được thay vì số ảnh mỗi lần gửi
