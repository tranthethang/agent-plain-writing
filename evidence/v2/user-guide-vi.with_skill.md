# Xuất báo cáo bán hàng theo ngày

Dùng cách này để xuất bảng tổng kết bán hàng cuối ngày ra tệp CSV. Các bước áp dụng cho KoraPOS trên iPad và máy tính bảng Android.

## Các bước

1. Mở **KoraPOS**.
2. Chạm **Báo cáo** ở thanh dưới cùng.
3. Chọn **Doanh thu ngày**.
4. Chọn một ngày trên lịch, tối đa 90 ngày trước.
5. Chạm **Xuất CSV**.
6. Chọn **Lưu vào tệp** hoặc **Gửi qua email**. Chờ tối đa 15 giây để tệp `sales-YYYY-MM-DD.csv` xuất hiện.

## Xử lý lỗi thường gặp

| Hiện tượng | Nguyên nhân | Cách xử lý |
| --- | --- | --- |
| Chạm **Xuất CSV** nhưng không thấy gì | Máy đang mất mạng | Kết nối Wi-Fi, rồi chạm **Xuất CSV** lại. |
| Tệp rỗng (0 byte) | Ngày đó chưa có đơn đã thanh toán | Chọn ngày khác. |
| Gửi qua email thất bại | Chưa cài email cửa hàng | Nhờ quản lý thêm trong **Cài đặt** > **Hồ sơ cửa hàng**. |
