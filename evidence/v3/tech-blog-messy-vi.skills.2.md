# File tạm của ảnh hỏng làm đầy ổ đĩa, chức năng tải ảnh chết 3 tiếng

Thứ Bảy đó, chức năng tải ảnh lên của chúng tôi chết suốt 3 tiếng. Người phát hiện là một bạn chăm sóc khách hàng. Ổ đĩa 200 GB đã đầy cứng mà nhóm không nhận được cảnh báo nào, vì chúng tôi không hề có cảnh báo ổ đĩa.

## Tôi đã đoán sai hướng

Ban đầu tôi đổ cho traffic tăng đột biến. Nhưng khi xem biểu đồ, traffic vẫn bình thường. Tôi mất khoảng 40 phút cho hướng này.

## File tạm chỉ được xóa khi resize thành công

Mỗi lần người dùng tải ảnh lên, worker resize ghi một file tạm rồi mới tạo thumbnail. Lệnh xóa file tạm chỉ chạy khi resize thành công.

Gặp ảnh hỏng, bước resize báo lỗi và worker không đi tới lệnh xóa. File tạm của ảnh đó nằm lại trên ổ mãi. Worker đã chạy như vậy suốt 5 tháng, và các file sót lại tích lũy cho đến khi ổ hết chỗ.

Nếu bạn có worker ghi file tạm, hãy đọc lại đoạn xử lý lỗi của nó. Câu cần hỏi là khi bước ở giữa thất bại thì ai xóa file.

## Hai thay đổi

Chúng tôi chuyển lệnh xóa file tạm vào khối `finally`. Khối này chạy cả khi resize thành công lẫn khi resize lỗi, nên ảnh hỏng không còn để lại file.

Chúng tôi cũng thêm cảnh báo khi ổ đĩa đầy 80%, để nhóm biết ổ sắp hết chỗ trước khi nó đầy cứng.

Số người dùng bị ảnh hưởng trong 3 tiếng đó thì tôi chưa đếm, nên bài này chưa có con số ấy.

<!-- report -->

- **Mở bài:** tôi không dùng câu "trong thời đại công nghệ phát triển như vũ bão...". Câu đó chung chung và nằm trong danh sách cụm cần tránh, nên bài vào thẳng sự cố.
- **Công cụ log:** tôi bỏ chuyện đổi công cụ log, vì ghi chú không cho thấy nó liên quan đến sự cố.
- **Độ dài:** bài ngắn hơn mức 300–500 từ của loại bài ngắn, vì tôi không thêm chi tiết ngoài ghi chú.
- **Kiểm tra:** script chạy không báo vi phạm, chỉ cảnh báo một đoạn hơi dài. Sau lần chạy đó tôi cắt vài câu suy diễn và sửa nhẹ câu chữ, chưa chạy lại.
- **Nên bổ sung trước khi đăng:**
  - Các file tạm còn sót đã được dọn thế nào, và chức năng được khôi phục ra sao? Khối `finally` không xóa các file cũ.
  - Số người dùng bị ảnh hưởng, nếu bạn đếm được.
