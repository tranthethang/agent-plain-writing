# Email nhắc lịch bị gửi hai lần: khi thời gian ẩn của queue ngắn hơn thời gian gửi

Bên mình gửi email nhắc lịch hẹn cho các phòng khám. Scheduler đưa mỗi lời nhắc thành một message vào queue, rồi 4 worker đọc queue và gọi nhà cung cấp email.

Trong 6 ngày, 1.870 trên tổng số 41.200 email nhắc bị gửi hai lần, tức khoảng 4,5%. Bên mình không có chỗ nào đếm email trùng, và chỉ biết chuyện khi một bệnh nhân trả lời email, hỏi sao họ nhận tới hai cái.

Nguyên nhân: queue ẩn message trong **30 giây** sau khi một worker lấy nó, trong khi có lúc việc gửi email mất lâu hơn thế.

## Hai giả thuyết sai

**Scheduler.** Tuần trước đó bên mình vừa chạy thêm một scheduler thứ hai, nên mình đoán cả hai cùng đưa một lời nhắc vào queue. Mình lấy 50 lời nhắc bị gửi trùng ra tra: mỗi cái chỉ có một message trong queue. Giả thuyết này sai, và mình mất khoảng 2 tiếng cho nó.

**Nhà cung cấp email.** Trang trạng thái của họ báo gửi chậm trong tuần đó, nên mình nghĩ có khi họ tự gửi lại. Nhưng log của họ ghi hai request riêng từ bên mình, với request id khác nhau. Đúng là bên mình đã gọi họ hai lần.

## Một job, hai worker

Đoạn log làm lộ ra vấn đề:

```
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 bắt đầu gửi đúng 30 giây sau worker 2, khi worker 2 vẫn chưa gửi xong.

Nếu hết 30 giây mà worker chưa xóa message, queue sẽ đưa message đó cho worker khác. Bình thường gửi một email mất 2 giây nên không sao. Tuần đó có lúc lên tới 48 giây. Ở ví dụ trên, worker 2 cần 39 giây, và cả hai worker đều gửi thành công.

## Tăng thời gian ẩn là chưa đủ

Đầu tiên bên mình chỉ tăng thời gian ẩn từ 30 lên 120 giây. Tưởng là ổn, nhưng hôm sau vẫn còn 12 email trùng: một lần deploy đã khởi động lại worker sau khi gửi và trước khi xóa message.

Thời gian ẩn dài hơn giúp ích khi gửi chậm, nhưng message đã gửi mà chưa kịp xóa thì vẫn sẽ được giao lại. Bên mình vẫn giữ mức 120 giây, nhưng cần thêm một lớp chặn ở phía worker.

## Cách sửa: ghi khóa duy nhất trước khi gửi

Trước khi gọi nhà cung cấp, worker ghi một dòng có khóa duy nhất trên `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

Nếu dòng đó đã có, worker bỏ qua và không gửi. Khi viết theo mẫu này, hãy dựa vào số dòng thực sự được chèn để quyết định: 0 dòng nghĩa là lời nhắc đã được ghi từ trước.

Sau khi thêm khóa duy nhất, bên mình ghi nhận 0 email trùng trong 14 ngày.

## Cái giá phải trả

**Có lời nhắc không được gửi.** Nếu worker chết sau khi ghi dòng và trước khi gửi, lần giao lại sẽ thấy dòng đã có và bỏ qua. Lời nhắc đó không bao giờ tự được gửi. Trong 14 ngày nói trên có 3 lời nhắc bị như vậy.

Để bù lại, giờ có một lượt kiểm tra hằng ngày liệt kê các dòng không có `send_ok`, rồi có người gửi lại bằng tay. Lưu ý rằng thiếu `send_ok` chưa chắc là email chưa đi: worker cũng có thể chết sau khi gọi nhà cung cấp và trước khi ghi log.

**Thêm độ trễ.** Lần ghi thêm này tốn khoảng 4 ms mỗi email.

Với lời nhắc lịch hẹn, cách này đổi nguy cơ gửi trùng lấy nguy cơ bỏ sót. Nếu áp dụng, bạn cần có cách phát hiện những lời nhắc bị sót.

## Nếu bạn đang vận hành một hệ thống tương tự

- So thời gian ẩn của queue với thời gian xử lý lúc chậm nhất, đừng chỉ với lúc bình thường.
- Tính đến trường hợp worker dừng giữa bước gửi và bước xóa message, chẳng hạn khi deploy.
- Đếm số email trùng, để không phải đợi người nhận báo cho bạn.

## Còn bỏ ngỏ

Bên mình chưa biết nhà cung cấp email có nhận idempotency key hay không. Mình đã hỏi bộ phận hỗ trợ của họ và chưa thấy trả lời. Mình cũng chưa đếm có bao nhiêu bệnh nhân đã phàn nàn.
