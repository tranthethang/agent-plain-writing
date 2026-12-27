# File tạm không được xóa làm đầy ổ đĩa và chặn tải ảnh lên 3 tiếng

Một ngày thứ Bảy, chức năng tải ảnh lên của chúng tôi chết suốt 3 tiếng. Người phát hiện là một bạn chăm sóc khách hàng. Chúng tôi không hề có cảnh báo ổ đĩa, nên hệ thống chẳng báo gì cho ai trong nhóm.

## Tôi nghi nhầm traffic

Ban đầu tôi đổ cho traffic tăng đột biến. Nhưng khi xem biểu đồ, traffic hoàn toàn bình thường.

Tôi mất khoảng 40 phút cho hướng này. Thứ thật sự có vấn đề là ổ đĩa 200 GB, lúc đó đã đầy cứng.

## File tạm chỉ được xóa khi resize thành công

Mỗi lần người dùng tải ảnh lên, worker resize ghi một file tạm rồi mới tạo thumbnail. Lỗi nằm ở bước dọn dẹp: worker chỉ xóa file tạm khi resize thành công.

Gặp ảnh hỏng, bước resize báo lỗi và file tạm của lần tải đó nằm lại trên ổ mãi. Worker đã chạy như vậy suốt 5 tháng, và file rác cứ thế tích lại cho đến khi hết chỗ.

## Hai thứ chúng tôi đã sửa

Việc xóa file tạm giờ nằm trong khối `finally`. Khối này chạy cả khi resize thành công lẫn khi nó báo lỗi, nên ảnh hỏng không còn để lại file.

Chúng tôi cũng thêm cảnh báo khi ổ đĩa đầy 80%. Sửa code xử lý được nguyên nhân lần này. Cảnh báo thì để nhóm biết ổ sắp đầy trước khi người dùng không tải được ảnh, kể cả khi thứ làm đầy ổ là chuyện khác.

Còn một việc tôi chưa làm: đếm số người dùng bị ảnh hưởng. Vì vậy tôi chưa biết 3 tiếng đó đã chặn bao nhiêu người.
