# Chặn email nhắc lịch gửi hai lần bằng khóa duy nhất trên reminder_id

Trong 6 ngày, hệ thống của chúng tôi gửi hai lần 1.870 trên tổng số 41.200 email nhắc lịch hẹn cho các phòng khám. Chúng tôi biết nhờ một bệnh nhân trả lời email, hỏi sao mình nhận tới hai cái. Chúng tôi không có chỗ nào đếm email trùng.

Luồng gửi khá đơn giản. Scheduler đưa mỗi lời nhắc thành một message vào queue, rồi 4 worker đọc queue và gọi nhà cung cấp email.

## Hai lần đoán sai

Tôi nghi scheduler trước tiên. Tuần trước đó chúng tôi vừa chạy thêm scheduler thứ hai, nên tôi nghĩ cả hai cùng đưa một lời nhắc vào queue. Tôi lấy 50 lời nhắc bị gửi hai lần ra tra, và cái nào cũng chỉ có một message trong queue. Giả thuyết đó sai, và tôi mất khoảng 2 tiếng.

Sau đó tôi đổ cho nhà cung cấp. Trang trạng thái của họ báo gửi chậm trong tuần đó, có khi họ tự gửi lại. Nhưng log của họ ghi hai request riêng từ phía chúng tôi, với hai request id khác nhau. Đúng là chúng tôi đã gọi họ hai lần.

## Một job chạy trên hai worker

Đoạn log này làm lộ ra vấn đề:

```
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Khi một worker lấy message, queue ẩn message đó trong 30 giây. Hết 30 giây mà worker chưa xóa thì queue đưa nó cho worker khác. Bình thường gửi một email mất 2 giây, nhưng tuần đó có lúc lên tới 48 giây. Trong đoạn log trên, worker 2 còn đang gửi thì worker 4 đã nhận đúng job ấy.

## Tăng thời gian ẩn chưa đủ

Chúng tôi thử chỉ tăng thời gian ẩn từ 30 lên 120 giây và tưởng thế là ổn. Hôm sau vẫn còn 12 email trùng. Một lần deploy đã khởi động lại worker sau khi gửi và trước khi xóa message, nên thời gian ẩn dài hơn không ngăn được trường hợp này. Chúng tôi vẫn giữ mức 120 giây.

## Ghi một dòng trước khi gửi

Cách sửa chúng tôi giữ đến giờ là để worker ghi một dòng trước khi gọi nhà cung cấp. Bảng này có khóa duy nhất trên `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

Nếu dòng đó đã có, worker bỏ qua và không gửi. Nhờ vậy, message có quay lại vì gửi chậm hay vì worker khởi động lại thì lời nhắc cũng không đi lần thứ hai. Sau khi thêm khóa, chúng tôi ghi nhận 0 email trùng trong 14 ngày. Lần ghi thêm này tốn khoảng 4 ms mỗi email.

## Cái giá: có lời nhắc không được gửi

Nếu worker chết sau khi ghi dòng và trước khi gửi, lời nhắc đó sẽ không bao giờ tự được gửi. Trong 14 ngày nói trên, 3 lời nhắc đã bị như vậy. Giờ chúng tôi có một lượt kiểm tra hằng ngày liệt kê các dòng không có `send_ok`, rồi một người gửi lại bằng tay.

Chúng tôi còn chưa biết nhà cung cấp có nhận idempotency key hay không. Tôi đã hỏi bộ phận hỗ trợ của họ và chưa thấy trả lời. Tôi cũng chưa đếm có bao nhiêu bệnh nhân phàn nàn.

<!-- report -->
- Tôi bỏ câu của marketing vì đó là lời quảng cáo, và bỏ chuyện đổi màu mẫu email vì không liên quan.
- Bạn nên kiểm tra trước khi đăng: nếu worker gửi xong nhưng chết trước khi ghi `send_ok`, lượt kiểm tra hằng ngày sẽ liệt kê dòng đó và việc gửi lại bằng tay sẽ tạo email trùng. Đây là suy luận của tôi, ghi chú không nhắc tới, nên tôi không đưa vào bài.
