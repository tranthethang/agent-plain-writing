# File tạm của ảnh hỏng làm đầy ổ đĩa, chức năng tải ảnh chết 3 tiếng

Thứ Bảy hôm đó, chức năng tải ảnh lên của chúng tôi chết suốt 3 tiếng. Người phát hiện là một bạn chăm sóc khách hàng. Chúng tôi không hề có cảnh báo ổ đĩa, nên hệ thống chẳng báo gì cho ai.

## Tôi đã nghi nhầm traffic

Ban đầu tôi đổ cho traffic tăng đột biến. Đến lúc xem biểu đồ thì traffic hoàn toàn bình thường. Hướng này ngốn mất khoảng 40 phút.

Thủ phạm là ổ đĩa 200 GB đã đầy cứng.

## Vì sao file tạm cứ nằm lại

Với mỗi lần tải lên, worker resize ghi một file tạm rồi mới tạo thumbnail. Lỗi nằm ở bước dọn dẹp: worker chỉ xóa file tạm khi resize thành công.

Gặp ảnh hỏng, bước resize báo lỗi và lệnh xóa không bao giờ chạy. File tạm của lần tải đó nằm lại trên đĩa mãi. Worker đã chạy như vậy suốt 5 tháng, và ổ đĩa cứ thế đầy lên mà chúng tôi không biết.

Nếu bạn có worker ghi file tạm, hãy mở code ra và xem nhánh lỗi. Lệnh xóa nằm sau bước xử lý trong luồng thành công thì sẽ bị bỏ qua khi bước đó ném lỗi.

## Hai thứ chúng tôi đã sửa

Đầu tiên, file tạm giờ được xóa trong khối `finally`. Resize thành công hay thất bại thì lệnh xóa vẫn chạy, nên ảnh hỏng không còn để lại rác.

Thứ hai, chúng tôi thêm cảnh báo khi ổ đĩa đầy 80%. Bản sửa trong code chặn được nguyên nhân lần này. Cảnh báo thì để chúng tôi biết ổ đang đầy trước khi người dùng không tải được ảnh.

## Điều tôi chưa biết

Tôi chưa biết có bao nhiêu người dùng bị ảnh hưởng trong 3 tiếng đó, vì tôi chưa đếm.

Với dịch vụ của bạn, có một việc kiểm tra được ngay: nếu ổ đĩa đầy dần, ai sẽ là người biết đầu tiên? Ở chỗ chúng tôi hôm thứ Bảy, đó là một bạn chăm sóc khách hàng.

<!-- report -->
- Tôi không dùng câu mở bài "trong thời đại công nghệ phát triển như vũ bão…". Đó là câu sáo, nên bài vào thẳng sự cố.
- Tôi bỏ chuyện đổi công cụ log, vì ghi chú không cho thấy nó liên quan đến sự cố.
- Bài dài khoảng 227 từ, ngắn hơn mức 300–500 từ cho bài ngắn, vì tôi không thêm chi tiết ngoài ghi chú. Bộ kiểm tra văn phong không báo vi phạm.
