Tôi từng nghĩ tăng TTL lên 15 phút là cách nhanh nhất để cứu database. Nhóm của tôi từng đặt cache 15 phút cho trang danh sách sản phẩm để giảm tải database. Mọi thứ êm đẹp suốt 2 tháng, cho tới sáng thứ Sáu khi bảng giá đổi lúc 9 giờ.

Sau một đợt giảm giá, khách vẫn thấy giá cũ trong 12 phút và đặt nhầm 40 đơn. Bài học đầu tiên rút ra là: cache theo thời gian cố định rất dễ gây lệch dữ liệu khi giá đổi đột ngột.

Phản xạ đầu tiên của nhóm là thử giảm TTL xuống 15 giây. Nhưng cách này không ổn, tải database tăng gấp đôi nên nhóm đành bỏ.

Cuối cùng, nhóm đã sửa bằng cách xóa cache theo sự kiện cập nhật giá và đặt thêm một TTL dự phòng 60 giây. Xóa cache ngay khi ghi dữ liệu mới giúp giảm độ trễ cập nhật xuống dưới 1 giây. Đồng thời, giữ TTL ngắn 60 giây sẽ làm lưới an toàn nếu sự kiện bị mất.

Dù vậy, bản sửa đầu tiên của tôi trên staging vẫn bị lỗi. Sự kiện xóa cache chạy trước khi transaction ghi giá commit, nên request kế tiếp nạp lại đúng cái giá cũ vào cache. Nhóm đã xử lý dứt điểm bằng cách chuyển việc phát sự kiện sang sau commit.
