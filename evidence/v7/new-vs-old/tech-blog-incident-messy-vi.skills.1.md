# Chặn email nhắc hẹn gửi hai lần bằng khóa duy nhất trên reminder_id

Trong 6 ngày, hệ thống nhắc lịch hẹn cho các phòng khám của chúng tôi đã gửi trùng 1.870 trên tổng số 41.200 email. Nguyên nhân là queue chỉ ẩn message 30 giây, trong khi có lần gửi kéo dài hơn thế, nên một worker khác nhận lại cùng message và gửi thêm lần nữa. Chúng tôi không có chỗ nào đếm email trùng. Chỉ khi một bệnh nhân trả lời email, hỏi sao nhận tới hai cái, chúng tôi mới biết.

Đường đi của một email khá ngắn. Scheduler đưa mỗi lời nhắc thành một message vào queue, rồi 4 worker đọc queue và gọi nhà cung cấp email.

## Tôi nghi scheduler trước

Tuần trước đó chúng tôi vừa chạy thêm scheduler thứ hai, nên tôi đoán cả hai cùng đưa một lời nhắc vào queue. Tôi lấy 50 lời nhắc bị gửi hai lần ra tra. Mỗi lời nhắc chỉ có một message trong queue, vậy là đoán sai. Tôi mất khoảng 2 tiếng cho hướng này.

## Rồi đến nhà cung cấp email

Trang trạng thái của họ báo gửi chậm trong tuần đó, nên tôi nghĩ có khi họ tự gửi lại. Log của họ lại ghi hai request riêng từ phía chúng tôi, với hai request id khác nhau. Chính chúng tôi đã gọi họ hai lần.

## Một job chạy trên hai worker

Đoạn log này làm lộ ra vấn đề:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Khi một worker lấy message, queue ẩn message đó trong 30 giây. Nếu hết 30 giây mà worker chưa xóa, queue đưa message cho worker khác. Bình thường gửi một email mất 2 giây, nhưng tuần đó có lúc lên tới 48 giây. Trong log trên, worker 4 bắt đầu gửi đúng 30 giây sau worker 2, lúc worker 2 còn đang chờ gửi xong.

## Tăng lên 120 giây vẫn còn trùng

Cách thử đầu tiên là chỉ tăng thời gian ẩn từ 30 lên 120 giây. Chúng tôi tưởng thế là ổn, nhưng hôm sau vẫn có 12 email trùng. Một lần deploy đã khởi động lại worker sau khi email được gửi và trước khi message được xóa. Message còn trong queue thì vẫn sẽ được giao lại, dù thời gian ẩn dài hơn. Chúng tôi vẫn giữ mức 120 giây.

## Ghi vào database trước khi gửi

Cách sửa giữ lại đến giờ là thêm một bước trước khi gọi nhà cung cấp. Worker ghi một dòng vào bảng `sent_reminders`, nơi `reminder_id` là khóa duy nhất:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

Nếu dòng đó đã có, worker bỏ qua và không gửi. Nhờ vậy, message được giao lại vì quá thời gian ẩn hay vì deploy đều dừng ở bước này. Trong 14 ngày sau khi thêm khóa, chúng tôi không thấy email trùng nào. Mỗi email tốn thêm khoảng 4 ms cho lần ghi.

## Đổi lại, có lời nhắc bị mất

Nếu worker chết sau khi ghi dòng và trước khi gửi, lần giao lại sẽ thấy dòng đã có và bỏ qua. Lời nhắc đó không bao giờ được gửi. Trong cùng 14 ngày, 3 lời nhắc đã rơi vào trường hợp này.

Giờ mỗi ngày chúng tôi chạy một lượt kiểm tra, liệt kê các dòng không có `send_ok`, rồi có người gửi lại bằng tay.

Tôi vẫn chưa biết nhà cung cấp có nhận idempotency key hay không. Tôi đã hỏi bộ phận hỗ trợ của họ và chưa thấy trả lời. Tôi cũng chưa đếm có bao nhiêu bệnh nhân phàn nàn.

<!-- report -->

Trình kiểm tra văn phong không báo lỗi, chỉ cảnh báo một câu hơi dài ở đoạn mở đầu.

- **Đã bỏ:** câu của marketing ("tiếp sức cho 300 phòng khám...") vì là lời quảng cáo, và chuyện đổi màu mẫu email vì không liên quan.
- **Thời gian ẩn:** tôi hiểu 30 giây là mức lúc xảy ra sự cố, còn hiện tại là 120 giây ("mức 120 thì vẫn giữ"). Bạn xác nhận lại giúp.
- **Nên kiểm tra trước khi đăng:** một dòng không có `send_ok` có thể vẫn đã được gửi, nếu worker chết sau khi gửi và trước khi ghi log. Khi đó gửi lại bằng tay sẽ tạo email trùng.
