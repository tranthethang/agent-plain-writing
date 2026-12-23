# Đừng đợi TTL hết hạn mới xóa cache giá sản phẩm

Tôi từng nghĩ đặt TTL 15 phút cho trang danh sách sản phẩm là cách nhanh nhất để giảm tải database. Mọi thứ êm đẹp suốt 2 tháng, cho tới sáng thứ Sáu khi bảng giá đổi lúc 9 giờ trong một đợt giảm giá.

Khách hàng vẫn thấy giá cũ suốt 12 phút sau đó. Trong khoảng thời gian lệch này, 40 đơn hàng đã bị đặt nhầm theo giá cũ.

## Hạ TTL xuống 15 giây làm tải database tăng gấp đôi

Phản xạ đầu tiên của tôi khá đơn giản: cache giữ giá lâu quá thì rút ngắn lại. Nhóm tôi giảm TTL xuống 15 giây rồi xem tải hệ thống.

Kết quả tệ hơn tôi tưởng. Tải database tăng gấp đôi vì quá nhiều request không còn trúng cache. Chuyện này chỉ mới dừng ở bước thử nghiệm, nhưng tôi hiểu ngay rằng cách đó không chịu nổi nếu lưu lượng tăng gấp 3 lần.

## Vì sao TTL cố định dễ gây lệch giá

Đặt thời gian cố định luôn buộc bạn chọn giữa hai cái dở. TTL dài giúp database nhẹ, nhưng khi giá đổi đột ngột thì dữ liệu cũ vẫn nằm lì trong cache. TTL ngắn giảm thời gian lệch, song lại đẩy phần lớn lượt đọc thẳng xuống database.

Lúc đó tôi mới nhận ra sai lầm của mình. Tôi từng coi thời gian hết hạn là cách duy nhất để làm mới cache. Sai rồi: lúc giá đổi mới là lúc phải xóa cache.

## Bản sửa đầu tiên trên staging vẫn sai

Nhóm tôi chuyển sang xóa cache theo sự kiện cập nhật giá. Cách này giúp giảm độ trễ cập nhật xuống dưới 1 giây, thay vì phải chờ đồng hồ đếm ngược.

Dù vậy, bản sửa đầu tiên của tôi vẫn dính lỗi ngay trên staging. Sự kiện xóa cache bắn ra trước khi transaction ghi giá commit. Một request chen vào đúng khe hở đó đọc trúng giá cũ trong database rồi nạp ngược lại vào cache.

Tôi đã sửa bằng cách chuyển chỗ phát sự kiện sang sau khi transaction commit xong. Từ đó, khi sự kiện xóa cache chạy, giá mới đã nằm gọn trong database và request kế tiếp nạp đúng giá.

## Giữ TTL 60 giây làm lớp dự phòng

Xóa cache sau commit giải quyết được luồng chính, nhưng sự kiện vẫn có thể bị mất. Nếu không có thời gian hết hạn, key bị lỡ sự kiện sẽ giữ giá cũ cho tới lần cập nhật sau.

Vì vậy, nhóm tôi giữ lại TTL ngắn ở mức 60 giây làm lớp dự phòng. Nếu sự kiện chạy bình thường, giá đổi ngay. Nếu sự kiện bị mất, cache vẫn tự hết hạn sau khoảng thời gian đó nên mức lệch bị chặn lại.

Nếu dịch vụ của bạn đang có cả cache lẫn transaction cập nhật dữ liệu, hãy mở đoạn code phát sự kiện xóa cache ra xem hôm nay. Nếu nó nằm bên trong transaction trước dòng commit, hãy dời nó ra sau commit rồi đặt kèm một mức TTL ngắn làm lớp dự phòng.
