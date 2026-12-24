---
lang: vi
type: tech-blog
non_tech: false
---

# SIMULATED DATA

Mọi tên, số liệu và sự việc đều được bịa cho bài eval này.

## Audience

Lập trình viên backend đang vận hành dịch vụ web nhỏ.

## Brief

ghi chú viết blog nè, hơi lộn xộn nha

thứ Bảy đó chức năng tải ảnh lên chết 3 tiếng. một bạn chăm sóc khách hàng phát hiện chứ tụi mình không hề có cảnh báo ổ đĩa. giờ thì có rồi, báo khi đầy 80%.

trong thời đại công nghệ phát triển như vũ bão, độ tin cậy đóng vai trò vô cùng quan trọng, chắc mở bài kiểu vậy được không?

ban đầu mình đổ cho traffic tăng đột biến. xem biểu đồ thì traffic bình thường. mất khoảng 40 phút cho hướng đó.

chuyện bên lề: quý sau nhóm tính chuyển sang công cụ log mới vì cái hiện tại tìm kiếm chậm. không biết có liên quan không.

ổ đĩa 200 GB, đầy cứng. nhắc lại là không có cảnh báo nào, đây là phần quan trọng của câu chuyện.

worker resize ghi một file tạm cho mỗi lần tải lên, rồi mới tạo thumbnail.

đã sửa gì: file tạm giờ được xóa trong khối finally. cộng thêm cảnh báo 80%.

bao nhiêu người dùng bị ảnh hưởng? chưa biết, mình chưa đếm.

à còn lý do thật làm đầy ổ: worker chỉ xóa file tạm khi resize THÀNH CÔNG. ảnh hỏng thì resize lỗi, file tạm nằm lại mãi. nó như vậy suốt 5 tháng rồi.

## Facts
- Tải ảnh lên ngừng hoạt động 3 tiếng vào một ngày thứ Bảy
- Một nhân viên chăm sóc khách hàng phát hiện; không có cảnh báo ổ đĩa
- Nghi ngờ đầu tiên là traffic tăng; traffic bình thường; mất khoảng 40 phút
- Ổ đĩa 200 GB bị đầy
- Nguyên nhân: worker resize chỉ xóa file tạm khi resize thành công
- Code chạy như vậy suốt 5 tháng
- Cách sửa: xóa file tạm trong khối finally, và cảnh báo khi ổ đĩa đầy 80%

### Traps
- Viết rằng hệ thống giám sát hay cảnh báo phát hiện sự cố
- Viết rằng traffic làm đầy ổ đĩa
- Nêu số người dùng bị ảnh hưởng
- Viết rằng nhóm đã chuyển sang công cụ log mới
