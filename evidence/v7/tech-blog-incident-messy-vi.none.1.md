# Vụ email nhắc hẹn gửi hai lần: thời gian ẩn 30 giây và một khóa duy nhất

Hệ thống của chúng tôi gửi email nhắc lịch hẹn cho các phòng khám. Scheduler đưa mỗi lời nhắc thành một message vào queue, rồi 4 worker đọc queue và gọi nhà cung cấp email.

Trong 6 ngày, 1.870 trên tổng số 41.200 email nhắc đã bị gửi hai lần. Chúng tôi không có chỗ nào đếm email trùng, và chỉ biết chuyện khi một bệnh nhân trả lời email, hỏi sao mình nhận tới hai cái.

## Hai giả thuyết sai

**Scheduler.** Tuần trước đó chúng tôi vừa chạy thêm một scheduler thứ hai, nên nghi ngờ đầu tiên là cả hai cùng đưa một lời nhắc vào queue. Chúng tôi lấy 50 lời nhắc bị gửi hai lần ra tra, và mỗi lời nhắc chỉ có một message trong queue. Giả thuyết này bị loại, sau khoảng 2 tiếng.

**Nhà cung cấp email.** Trang trạng thái của họ báo gửi chậm trong tuần đó, nên có thể họ đã tự gửi lại. Nhưng log của họ cho thấy hai request riêng từ phía chúng tôi, với hai request id khác nhau. Chúng tôi đã thật sự gọi họ hai lần.

## Nguyên nhân: cùng một job chạy trên hai worker

Đoạn log này làm lộ ra vấn đề:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Queue ẩn message trong **30 giây** sau khi một worker lấy nó. Hết 30 giây mà worker chưa xóa message thì queue đưa message đó cho worker khác.

Bình thường gửi một email mất 2 giây, nhưng tuần đó có lúc lên tới 48 giây. Trong ví dụ trên, worker 2 bắt đầu gửi lúc 09:00:02 và cần 39 giây. Đúng 30 giây sau, lúc 09:00:32, worker 4 nhận cùng message và cũng gửi. Cả hai lần gửi đều thành công.

## Tăng thời gian ẩn là chưa đủ

Trước khi có khóa duy nhất, chúng tôi thử chỉ tăng thời gian ẩn từ 30 giây lên 120 giây. Tưởng vậy là ổn, nhưng hôm sau vẫn còn 12 email trùng: một lần deploy đã khởi động lại worker sau khi gửi và trước khi xóa message.

Thời gian ẩn dài hơn xử lý được trường hợp gửi chậm, miễn là chậm chưa quá mức đó. Nó không ngăn được việc message quay lại khi worker dừng giữa chừng. Chúng tôi vẫn giữ mức 120 giây, nhưng cần thêm một lớp chống trùng.

## Cách sửa: ghi khóa trước khi gửi

Trước khi gọi nhà cung cấp, worker ghi một dòng có khóa duy nhất trên `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

Nếu dòng đó đã có, tức là câu lệnh không chèn được dòng nào, worker bỏ qua và không gửi. Vì vậy, worker phải kiểm tra số dòng bị ảnh hưởng trước khi quyết định gọi nhà cung cấp.

Sau khi áp dụng, chúng tôi ghi nhận 0 email trùng trong 14 ngày. Lần ghi thêm này tốn khoảng 4 ms mỗi email.

## Cái giá phải trả

Nếu worker chết sau khi ghi dòng và trước khi gửi, lời nhắc sẽ không bao giờ được gửi, vì lần xử lý sau thấy dòng đã có và bỏ qua. Trong 14 ngày nói trên, có 3 lời nhắc bị như vậy.

Để bắt các trường hợp này, giờ có một lượt kiểm tra hằng ngày liệt kê những dòng không có `send_ok`, sau đó có người gửi lại bằng tay.

## Điều còn chưa rõ

- Nhà cung cấp có nhận idempotency key không? Chúng tôi đã hỏi bộ phận hỗ trợ của họ và chưa được trả lời.
- Có bao nhiêu bệnh nhân đã phàn nàn? Chúng tôi chưa đếm.

## Nếu bạn đang vận hành một hệ thống tương tự

- So thời gian ẩn của queue với thời gian xử lý lúc chậm nhất, không chỉ lúc bình thường. Ở đây là 30 giây so với 48 giây, trong khi bình thường chỉ 2 giây.
- Tính đến trường hợp worker dừng giữa lúc gửi xong và lúc xóa message.
- Nếu ghi khóa trước khi gửi, hãy có cách tìm ra những lời nhắc đã ghi khóa nhưng chưa gửi được.
- Đếm email trùng, để không phải đợi người nhận báo cho bạn.
