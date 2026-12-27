# Chúng tôi chặn email nhắc lịch gửi hai lần bằng khóa duy nhất trên reminder_id

Một bệnh nhân trả lời email nhắc lịch hẹn, hỏi vì sao họ nhận tới hai cái. Nhờ vậy chúng tôi mới biết có lỗi, vì hệ thống không có chỗ nào đếm email trùng. Trong 6 ngày, 1.870 trên tổng số 41.200 email nhắc đã bị gửi hai lần.

Hệ thống này gửi email nhắc lịch cho các phòng khám. Scheduler đưa mỗi lời nhắc vào queue thành một message, rồi 4 worker đọc queue và gọi nhà cung cấp email.

## Hai lần đoán sai

Đầu tiên tôi nghi scheduler. Tuần trước đó chúng tôi vừa chạy thêm một scheduler thứ hai, nên tôi nghĩ cả hai cùng đưa một lời nhắc vào queue. Tôi lấy 50 lời nhắc bị gửi hai lần ra tra, và cái nào cũng chỉ có một message trong queue. Giả thuyết này sai, và tôi mất khoảng 2 tiếng cho nó.

Sau đó tôi đổ cho nhà cung cấp. Trang trạng thái của họ báo gửi chậm trong tuần đó, nên có thể họ đã tự gửi lại. Log của họ lại cho thấy hai request riêng từ phía chúng tôi, với hai request id khác nhau. Chính chúng tôi đã gọi họ hai lần.

## Một job chạy trên hai worker

Đoạn log này làm lộ ra vấn đề:

```
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Khi một worker lấy message, queue ẩn message đó trong 30 giây. Hết 30 giây mà worker chưa xóa, queue đưa message cho worker khác. Bình thường gửi một email mất 2 giây, nhưng tuần đó có lúc lên tới 48 giây. Với job trên, worker 2 cần tới 39s, nên worker 4 nhận cùng message khi worker 2 còn đang gửi.

## Tăng thời gian ẩn chưa đủ

Trước khi có khóa duy nhất, chúng tôi thử chỉ tăng thời gian ẩn từ 30 giây lên 120 giây. Tưởng vậy là ổn, nhưng hôm sau vẫn còn 12 email trùng. Một lần deploy đã khởi động lại worker sau khi nó gửi email và trước khi nó xóa message. Message còn trong queue thì sẽ được giao lại, dù thời gian ẩn dài hơn. Chúng tôi vẫn giữ mức 120 giây.

## Ghi vào database trước khi gửi

Cách sửa chúng tôi dùng đến giờ là để worker ghi một dòng, có khóa duy nhất trên `reminder_id`, trước khi gọi nhà cung cấp:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

Nếu dòng đó đã có, worker bỏ qua và không gửi. Lần ghi thêm này tốn khoảng 4 ms mỗi email. Trong 14 ngày sau khi áp dụng, số email trùng là 0.

## Cái giá: có lời nhắc không được gửi

Nếu worker chết sau khi ghi dòng và trước khi gửi, lần giao lại sẽ thấy dòng đã có và bỏ qua. Lời nhắc đó không bao giờ được gửi đi. Cũng trong 14 ngày trên, 3 lời nhắc đã rơi vào trường hợp này.

Giờ chúng tôi có một lượt kiểm tra hằng ngày, liệt kê các dòng không có `send_ok`, rồi một người gửi lại bằng tay. Nếu bạn áp dụng cách này, hãy chuẩn bị sẵn bước kiểm tra đó.

Tôi vẫn chưa biết nhà cung cấp có nhận idempotency key hay không. Tôi đã hỏi bộ phận hỗ trợ của họ và đang chờ trả lời. Tôi cũng chưa đếm có bao nhiêu bệnh nhân phàn nàn.
