# Đầy ổ đĩa vì file tạm: sự cố 3 tiếng không tải được ảnh

Một ngày thứ Bảy, chức năng tải ảnh lên của chúng tôi ngừng hoạt động trong 3 tiếng. Nguyên nhân là ổ đĩa 200 GB đã đầy cứng vì file tạm của worker resize không được xóa khi xử lý lỗi. Người phát hiện sự cố là một bạn chăm sóc khách hàng, vì lúc đó chúng tôi không hề có cảnh báo ổ đĩa.

Số người dùng bị ảnh hưởng thì chúng tôi chưa đếm, nên chưa biết.

## Đi nhầm hướng: traffic tăng đột biến

Giả thuyết đầu tiên của chúng tôi là traffic tăng đột biến. Biểu đồ lại cho thấy traffic bình thường. Chúng tôi mất khoảng 40 phút cho hướng này.

## Nguyên nhân: file tạm chỉ được xóa khi thành công

Với mỗi lần tải ảnh lên, worker resize ghi một file tạm rồi mới tạo thumbnail. Worker chỉ xóa file tạm đó khi resize **thành công**. Gặp ảnh hỏng, bước resize báo lỗi và file tạm nằm lại mãi.

Lỗi này đã tồn tại suốt 5 tháng. File tạm tích lại cho đến khi ổ 200 GB không còn chỗ trống.

## Cách sửa

Chúng tôi chuyển bước xóa file tạm vào khối `finally`, để file được xóa dù resize thành công hay thất bại.

Nếu worker của bạn cũng tạo file tạm, hãy kiểm tra xem file có được xóa ở nhánh lỗi hay không. Một đầu vào hỏng là đủ để đi vào nhánh đó.

## Phần quan trọng: không có cảnh báo nào

Ổ đĩa đầy mà hệ thống không báo gì cho chúng tôi. Giờ chúng tôi đã thêm cảnh báo khi ổ đĩa đầy 80%.

Với một dịch vụ web nhỏ, bạn nên tự hỏi: nếu ổ đĩa sắp đầy, ai sẽ biết trước, hệ thống cảnh báo hay người đang trả lời khách hàng?
