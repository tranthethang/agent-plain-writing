# Email nhắc lịch bị gửi hai lần: thủ phạm là thời gian ẩn 30 giây của queue

Bên mình gửi email nhắc lịch hẹn cho các phòng khám. Scheduler đưa mỗi lời nhắc thành một message vào queue, rồi 4 worker đọc queue và gọi nhà cung cấp email.

Trong 6 ngày, 1.870 trên tổng số 41.200 email nhắc bị gửi hai lần, tức khoảng 4,5%. Bên mình không có chỗ nào đếm email trùng, nên chỉ biết khi một bệnh nhân trả lời email hỏi sao họ nhận tới hai cái.

Nguyên nhân: queue ẩn message trong **30 giây** sau khi một worker lấy nó. Hết 30 giây mà worker chưa xóa message thì queue giao nó cho worker khác. Bình thường gửi một email mất 2 giây, nhưng tuần đó có lúc lên tới 48 giây.

## Hai lần đoán sai

**Scheduler.** Tuần trước đó bên mình vừa chạy thêm một scheduler thứ hai, nên mình nghĩ cả hai cùng đưa một lời nhắc vào queue. Mình lấy 50 lời nhắc bị gửi hai lần ra tra, và mỗi cái chỉ có một message trong queue. Giả thuyết này sai, và mình mất khoảng 2 tiếng cho nó.

**Nhà cung cấp email.** Trang trạng thái của họ báo gửi chậm trong tuần đó, nên mình nghĩ có khi họ tự gửi lại. Nhưng log của họ ghi hai request riêng từ bên mình, với hai request id khác nhau. Đúng là bên mình đã gọi họ hai lần.

## Đoạn log làm lộ vấn đề

Cùng một job xuất hiện ở hai worker:

```
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 bắt đầu gửi đúng 30 giây sau worker 2, khi worker 2 vẫn đang chờ. Lần gửi của worker 2 mất 39 giây, dài hơn thời gian ẩn. Vì vậy queue giao message cho worker 4, và cả hai đều gửi thành công.

## Tăng thời gian ẩn là chưa đủ

Trước khi có cách sửa hiện tại, bên mình thử chỉ tăng thời gian ẩn từ 30 lên 120 giây. Tưởng vậy là ổn, nhưng hôm sau vẫn còn 12 email trùng: một lần deploy đã khởi động lại worker sau khi gửi email và trước khi xóa message.

Thời gian ẩn dài hơn giúp được trường hợp gửi chậm, nhưng message chưa bị xóa thì vẫn sẽ được giao lại. Bên mình vẫn giữ mức 120 giây, và cần thêm một lớp chặn ở phía worker.

## Cách sửa: ghi khóa duy nhất trước khi gửi

Trước khi gọi nhà cung cấp, worker ghi một dòng có khóa duy nhất trên `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

Nếu dòng đó đã có, tức là câu lệnh không chèn thêm gì, worker bỏ qua và không gửi.

Sau khi áp dụng, bên mình ghi nhận 0 email trùng trong 14 ngày. Lần ghi thêm này tốn khoảng 4 ms mỗi email.

## Cái giá: có lời nhắc không được gửi

Nếu worker chết sau khi ghi dòng đó và trước khi gửi, lời nhắc sẽ không bao giờ được gửi tự động, vì lần xử lý sau thấy dòng đã có và bỏ qua. Trong 14 ngày nói trên, có 3 lời nhắc bị như vậy.

Để bắt các trường hợp này, giờ có một lượt kiểm tra hằng ngày liệt kê các dòng không có `send_ok`, rồi có người gửi lại bằng tay.

Nếu dịch vụ của bạn cũng dùng queue có thời gian ẩn, hãy so con số đó với thời gian xử lý lúc chậm nhất, không chỉ lúc bình thường. Và hãy tính cả trường hợp worker bị khởi động lại giữa chừng.

## Những điều còn chưa rõ

- Nhà cung cấp email có nhận idempotency key không? Bên mình đã hỏi bộ phận hỗ trợ của họ nhưng chưa được trả lời.
- Có bao nhiêu bệnh nhân đã phàn nàn? Mình chưa đếm.

---

*Nền tảng của chúng tôi hiện phục vụ 300 phòng khám.*
