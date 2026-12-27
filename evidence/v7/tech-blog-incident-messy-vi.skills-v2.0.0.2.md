# Chặn email nhắc hẹn gửi hai lần bằng khóa duy nhất trên reminder_id

Trong 6 ngày, hệ thống của chúng tôi gửi trùng 1.870 trên tổng số 41.200 email nhắc lịch hẹn cho các phòng khám. Chúng tôi biết nhờ một bệnh nhân trả lời email, hỏi sao mình nhận tới hai cái. Bên tôi không có chỗ nào đếm email trùng.

Luồng gửi khá đơn giản. Scheduler đưa mỗi lời nhắc thành một message vào queue, rồi 4 worker đọc queue và gọi nhà cung cấp email.

## Hai lần đoán sai

Tôi nghi scheduler trước tiên. Tuần trước đó chúng tôi vừa chạy thêm một scheduler thứ hai, nên tôi nghĩ cả hai cùng đưa một lời nhắc vào queue. Tôi lấy 50 lời nhắc bị gửi hai lần ra tra, và cái nào cũng chỉ có một message trong queue. Giả thuyết đó sai, còn tôi mất khoảng 2 tiếng.

Sau đó tôi đổ cho nhà cung cấp. Trang trạng thái của họ báo gửi chậm trong tuần đó, nên có khi họ tự gửi lại. Log của họ lại ghi hai request riêng từ phía chúng tôi, với hai request id khác nhau. Đúng là chúng tôi đã gọi họ hai lần.

## Hai worker cùng làm một job

Đoạn log này mới làm lộ vấn đề:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Khi một worker lấy message, queue ẩn message đó trong 30 giây. Hết 30 giây mà worker chưa xóa thì queue đưa nó cho worker khác. Bình thường gửi một email mất 2 giây, nhưng tuần đó có lúc lên tới 48 giây. Trong log trên, worker 2 mất 39s, nên worker 4 nhận cùng job khi worker 2 còn đang gửi.

## Tăng thời gian ẩn chưa đủ

Chúng tôi thử chỉ tăng thời gian ẩn từ 30 lên 120 giây. Tưởng đã ổn, nhưng hôm sau vẫn còn 12 email trùng. Một lần deploy đã khởi động lại worker sau khi gửi và trước khi xóa message, và thời gian ẩn dài hơn không ngăn được message đó quay lại queue. Chúng tôi vẫn giữ mức 120 giây.

## Ghi vào database trước khi gửi

Cách sửa còn giữ đến giờ là thêm một khóa duy nhất trên `reminder_id`. Trước khi gọi nhà cung cấp, worker ghi một dòng:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

Nếu dòng đó đã có, worker bỏ qua và không gửi. Nhờ vậy, message có quay lại queue thì lời nhắc cũng không đi lần nữa. Trong 14 ngày sau khi thêm khóa, chúng tôi có 0 email trùng. Lần ghi thêm này tốn khoảng 4 ms mỗi email.

## Cái giá là có lời nhắc không được gửi

Nếu worker chết sau khi ghi dòng đó và trước khi gửi, lời nhắc sẽ không bao giờ tự được gửi. Trong 14 ngày kể trên, 3 lời nhắc bị như vậy. Giờ chúng tôi có một lượt kiểm tra hằng ngày, liệt kê các dòng không có `send_ok`, rồi một người gửi lại bằng tay.

Tôi vẫn chưa biết nhà cung cấp có nhận idempotency key hay không. Chúng tôi đã hỏi bộ phận hỗ trợ của họ và chưa thấy trả lời. Nếu bạn cũng đặt khóa trước lúc gửi, hãy chuẩn bị sẵn cách tìm ra những dòng đã ghi mà chưa gửi được.
