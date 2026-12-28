# Email nhắc lịch bị gửi hai lần vì queue giao lại message sau 30 giây

Trong 6 ngày, 1.870 trên tổng số 41.200 email nhắc lịch hẹn mà chúng tôi gửi cho các phòng khám đã bị gửi hai lần. Chúng tôi biết chuyện nhờ một bệnh nhân trả lời email, hỏi sao họ nhận tới hai cái. Hệ thống lúc đó không có chỗ nào đếm email trùng. Nguyên nhân là có lần gửi kéo dài quá 30 giây, và queue đưa cùng một message cho worker thứ hai.

Luồng gửi khá đơn giản. Scheduler đưa mỗi lời nhắc vào queue thành một message, rồi 4 worker đọc queue và gọi nhà cung cấp email.

## Hai hướng tôi đoán sai

Đầu tiên tôi nghi scheduler. Tuần trước đó chúng tôi vừa chạy thêm một scheduler thứ hai, nên có vẻ cả hai cùng đưa một lời nhắc vào queue. Tôi lấy 50 lời nhắc bị gửi hai lần ra tra, và cái nào cũng chỉ có một message trong queue. Giả thuyết này sai, và tôi mất khoảng 2 tiếng cho nó.

Sau đó tôi đổ cho nhà cung cấp. Trang trạng thái của họ báo gửi chậm trong tuần đó, nên tôi nghĩ có khi họ tự gửi lại. Log của họ lại cho thấy hai request riêng từ phía chúng tôi, với request id khác nhau. Đúng là chúng tôi đã gọi họ hai lần.

## Cùng một job chạy ở hai worker

Đoạn log này của chúng tôi làm lộ vấn đề:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Khi một worker lấy message, queue ẩn message đó trong 30 giây. Nếu hết 30 giây mà worker chưa xóa, queue đưa message cho worker khác. Bình thường gửi một email mất 2 giây, nhưng tuần đó có lúc lên tới 48 giây. Ở job trên, worker 2 gửi lâu hơn 30 giây, nên worker 4 nhận cùng job khi worker 2 còn đang gửi.

## Tăng lên 120 giây vẫn còn email trùng

Trước tiên chúng tôi thử chỉ tăng thời gian ẩn từ 30 lên 120 giây. Tưởng vậy là ổn, nhưng hôm sau vẫn còn 12 email trùng. Một lần deploy đã khởi động lại worker sau khi email được gửi và trước khi message bị xóa. Thời gian ẩn dài hơn không ngăn được trường hợp này, vì message chưa xóa rồi sẽ được giao lại. Chúng tôi vẫn giữ mức 120 giây.

## Ghi một dòng trước khi gửi

Cách sửa chúng tôi giữ đến giờ là đặt khóa duy nhất trên `reminder_id`. Trước khi gọi nhà cung cấp, worker ghi một dòng:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

Nếu dòng đó đã có, câu lệnh không ghi thêm gì, và worker bỏ qua lời nhắc. Nhờ vậy, message bị giao lại cũng không dẫn đến lần gọi thứ hai. Trong 14 ngày sau khi thêm khóa, chúng tôi có 0 email trùng.

## Cái giá và những gì còn chưa rõ

Lần ghi thêm tốn khoảng 4 ms mỗi email. Đáng ngại hơn, nếu worker chết sau khi ghi dòng và trước khi gửi, lời nhắc sẽ không bao giờ được gửi, vì lần giao sau thấy dòng đã có. Trong 14 ngày đó, 3 lời nhắc đã bị như vậy. Giờ mỗi ngày có một lượt kiểm tra liệt kê các dòng không có `send_ok`, rồi một người gửi lại bằng tay.

Chúng tôi chưa biết nhà cung cấp có nhận idempotency key (mã giúp bên nhận bỏ qua request lặp) hay không. Tôi đã hỏi bộ phận hỗ trợ của họ và chưa được trả lời. Tôi cũng chưa đếm có bao nhiêu bệnh nhân phàn nàn.
