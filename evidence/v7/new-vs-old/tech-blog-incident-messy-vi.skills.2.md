# Thêm khóa duy nhất theo reminder_id để email nhắc hẹn không bị gửi hai lần

Chúng tôi gửi email nhắc lịch hẹn cho các phòng khám, và suốt 6 ngày, 1.870 trên tổng số 41.200 email nhắc đã bị gửi hai lần. Hệ thống không có chỗ nào đếm email trùng. Chúng tôi chỉ biết khi một bệnh nhân trả lời email, hỏi sao lại nhận tới hai cái.

Nguyên nhân nằm ở queue. Scheduler đưa mỗi lời nhắc vào queue thành một message, rồi 4 worker đọc queue và gọi nhà cung cấp email. Khi một worker lấy message, queue ẩn message đó trong 30 giây. Hết 30 giây mà worker chưa xóa, queue đưa nó cho worker khác. Bình thường gửi một email mất 2 giây, nhưng tuần đó có lúc lên tới 48 giây.

## Hai hướng đoán sai

Tôi đoán do scheduler trước. Tuần trước đó chúng tôi vừa chạy thêm scheduler thứ hai, nên có vẻ cả hai cùng đưa một lời nhắc vào queue. Tôi lấy 50 lời nhắc bị gửi hai lần ra tra, và mỗi cái chỉ có một message trong queue. Hướng này tốn khoảng 2 tiếng.

Sau đó tôi đổ cho nhà cung cấp. Trang trạng thái của họ báo gửi chậm trong tuần đó, nên tôi nghĩ có khi họ tự gửi lại. Log của họ lại cho thấy hai request riêng từ phía chúng tôi, với request id khác nhau. Đúng là chúng tôi đã gọi họ hai lần.

## Một job chạy trên hai worker

Đoạn log này làm lộ ra vấn đề:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Lần gửi của worker 2 kéo dài (`took=39s`). Đúng 30 giây sau khi worker 2 bắt đầu, worker 4 nhận cùng job đó và gửi thêm một lần. Cả hai lần đều thành công.

## Tăng thời gian ẩn lên 120 giây chưa đủ

Trước khi có khóa duy nhất, chúng tôi thử chỉ tăng thời gian ẩn từ 30 lên 120 giây. Tưởng vậy là ổn, nhưng hôm sau vẫn còn 12 email trùng. Một lần deploy đã khởi động lại worker sau khi gửi và trước khi xóa message. Thời gian chờ dài hơn không giúp được ở đây: message chưa bị xóa thì queue vẫn sẽ giao lại. Chúng tôi vẫn giữ mức 120 giây.

## Ghi một dòng trước khi gửi

Cách sửa chúng tôi giữ đến giờ: trước khi gọi nhà cung cấp, worker ghi một dòng vào bảng `sent_reminders`, với khóa duy nhất trên `reminder_id`.

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

Nếu dòng đó đã có, worker bỏ qua và không gửi. Nhờ vậy, message có bị giao lại vì gửi chậm hay vì worker khởi động lại thì lời nhắc cũng không đi lần thứ hai. Trong 14 ngày sau khi thêm khóa, số email trùng là 0.

## Cái giá và những gì còn chưa rõ

Nếu worker chết sau khi ghi dòng đó và trước khi gửi, lời nhắc sẽ không bao giờ được gửi tự động, vì lần giao lại thấy dòng đã có và bỏ qua. Trong 14 ngày đó có 3 lời nhắc bị như vậy. Giờ mỗi ngày có một lượt kiểm tra liệt kê các dòng không có `send_ok`, rồi một người gửi lại bằng tay. Lần ghi thêm cũng tốn khoảng 4 ms cho mỗi email.

Tôi chưa biết nhà cung cấp có nhận idempotency key không. Tôi đã hỏi bộ phận hỗ trợ của họ và chưa thấy trả lời. Tôi cũng chưa đếm có bao nhiêu bệnh nhân phàn nàn.
