# Xóa cache theo sự kiện sau khi commit để hết lệch giá

Tôi từng đặt cache 15 phút cho trang danh sách sản phẩm để giảm tải database. Cách này giữ cho database nhẹ gánh, cho tới khi có một đợt giảm giá đột ngột. Khách vẫn thấy giá cũ trong 12 phút và đặt nhầm 40 đơn.

Lúc đó tôi mới thấy rõ mặt trái của TTL dài cố định. Khi giá đổi bất chợt, cache không tự biết để làm mới. Bạn càng kéo dài TTL để cứu database thì cửa sổ lệch dữ liệu càng lớn.

## Vì sao hạ TTL xuống 15 giây thất bại

Phản xạ đầu tiên của tôi là hạ TTL xuống 15 giây. Tôi nghĩ hết 15 giây thì cache tự nạp lại giá mới, khỏi phải động vào luồng ghi.

Kết quả là tải database tăng gấp đôi ngay sau đó. Tôi bỏ ngay. Hạ TTL quá ngắn chỉ đẩy gánh nặng xuống thẳng database, đánh đổi lỗi lệch giá lấy quá tải.

## Bẫy xóa cache trước khi commit

Tôi chuyển sang xóa cache ngay khi có sự kiện cập nhật giá. Trên staging, tôi vấp ngay một lỗi. Sự kiện xóa cache bắn ra trước khi transaction ghi giá commit.

Khoảng hở đó ngắn, nhưng vẫn đủ để request kế tiếp đọc database và nạp lại đúng giá cũ vào cache. Dời bước phát sự kiện sang sau commit, cache nạp đúng giá mới và độ trễ giảm xuống dưới 1 giây.

## Giữ TTL 60 giây làm lưới dự phòng

Xóa cache theo sự kiện không có nghĩa là bỏ hẳn TTL. Tôi vẫn giữ TTL 60 giây để phòng hờ.

Nếu một sự kiện bị mất, cache vẫn tự hết hạn sau 60 giây thay vì giữ giá cũ quá lâu. Bạn không cần đặt cược toàn bộ vào sự kiện khi có sẵn một ngưỡng hết hạn ngắn phía sau.
