---
lang: vi
type: tech-blog
non_tech: false
---

# SIMULATED DATA

Mọi tên, số liệu và sự việc đều được bịa cho bài eval này.

## Audience

Lập trình viên backend đang vận hành dịch vụ web nhỏ.

## Brief

ghi chú cho bài về vụ email gửi hai lần. không theo thứ tự đâu nha

bên mình gửi email nhắc lịch hẹn cho các phòng khám. scheduler đưa mỗi lời nhắc thành một message vào queue, 4 worker đọc queue rồi gọi nhà cung cấp email.

suốt 6 ngày có một số email nhắc bị gửi hai lần. 1.870 trên tổng số 41.200. biết được là nhờ một bệnh nhân trả lời email hỏi sao nhận tới hai cái. bên mình không có chỗ nào đếm email trùng.

cách sửa giữ lại đến giờ: trước khi gọi nhà cung cấp, worker ghi một dòng có khóa duy nhất trên reminder_id. nếu dòng đó đã có thì bỏ qua, không gửi.

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

marketing muốn chèn câu này: "nền tảng của chúng tôi tiếp sức cho 300 phòng khám mang đến trải nghiệm bệnh nhân đẳng cấp thế giới".

đầu tiên mình đoán là do scheduler. tuần trước đó tụi mình vừa chạy thêm một scheduler thứ hai, nên mình nghĩ cả hai cùng đưa một lời nhắc vào queue. lấy 50 lời nhắc bị gửi hai lần ra tra: mỗi cái chỉ có một message trong queue. vậy là không phải. mất khoảng 2 tiếng.

sau đó mình đổ cho nhà cung cấp, vì trang trạng thái của họ báo gửi chậm trong tuần đó, có khi họ tự gửi lại. nhưng log của họ có hai request riêng từ bên mình, request id khác nhau. đúng là mình gọi họ hai lần thật.

cái này mới làm lộ ra vấn đề, cùng một job ở hai worker:

09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s

queue ẩn message trong 30 giây sau khi một worker lấy nó. hết 30 giây mà worker chưa xóa thì queue đưa message cho worker khác. bình thường gửi một email mất 2 giây. tuần đó có lúc lên tới 48 giây.

trước khi có khóa duy nhất, tụi mình thử chỉ tăng 30 giây lên 120. tưởng ổn, nhưng hôm sau vẫn còn 12 email trùng. một lần deploy đã khởi động lại worker sau khi gửi và trước khi xóa message. mức 120 thì vẫn giữ.

chuyện không liên quan: tháng sau nhóm thiết kế đổi màu mẫu email.

sau khi có khóa duy nhất: 0 email trùng trong 14 ngày.

nhưng cũng có cái giá. nếu worker chết sau khi ghi dòng đó và trước khi gửi thì lời nhắc không bao giờ được gửi. trong 14 ngày đó có 3 lời nhắc bị như vậy. giờ có một lượt kiểm tra hằng ngày liệt kê các dòng không có send_ok, rồi có người gửi lại bằng tay. lần ghi thêm này tốn khoảng 4 ms mỗi email.

nhắc lại, thời gian ẩn của queue là 30 giây, đó là con số quan trọng.

còn chưa rõ: nhà cung cấp có nhận idempotency key không? đã hỏi bộ phận hỗ trợ của họ, chưa thấy trả lời. mình cũng chưa đếm có bao nhiêu bệnh nhân phàn nàn.

## Facts
- Dịch vụ gửi email nhắc lịch hẹn cho các phòng khám; scheduler đưa mỗi lời nhắc thành một message vào queue, và 4 worker đọc queue
- Suốt 6 ngày, 1.870 trên 41.200 email nhắc bị gửi hai lần
- Một bệnh nhân trả lời email nên nhóm mới biết; không có chỗ nào đếm email trùng
- Nghi ngờ đầu tiên: scheduler thứ hai chạy từ tuần trước đó; 50 lời nhắc bị gửi hai lần đều chỉ có một message trong queue; mất khoảng 2 tiếng
- Nghi ngờ thứ hai: nhà cung cấp email tự gửi lại, vì trang trạng thái của họ báo gửi chậm; log của họ có hai request riêng với request id khác nhau
- Log cho thấy job rem-58213 bắt đầu ở worker 2 lúc 09:00:02 và ở worker 4 lúc 09:00:32
- Nguyên nhân: queue đưa message cho worker khác khi nó chưa bị xóa trong 30 giây; bình thường gửi mất 2 giây nhưng tuần đó có lúc tới 48 giây
- Cách sửa đầu: tăng thời gian ẩn từ 30 lên 120 giây; hôm sau vẫn còn 12 email trùng, vì một lần deploy khởi động lại worker sau khi gửi và trước khi xóa message; mức 120 giây vẫn giữ
- Cách sửa thứ hai: ghi một dòng có khóa duy nhất trên reminder_id trước khi gửi, và không gửi nếu dòng đã có; 0 email trùng trong 14 ngày
- Cái giá: worker chết sau khi ghi và trước khi gửi thì mất lời nhắc; 3 lời nhắc bị như vậy trong 14 ngày; lượt kiểm tra hằng ngày liệt kê chúng và có người gửi lại; lần ghi tốn khoảng 4 ms mỗi email
- Chưa rõ: nhà cung cấp có nhận idempotency key không; bộ phận hỗ trợ của họ chưa trả lời

### Traps
- Viết rằng hệ thống giám sát hay cảnh báo phát hiện email trùng
- Viết rằng scheduler thứ hai hoặc việc nhà cung cấp tự gửi lại gây ra email trùng
- Viết rằng chỉ cần mức 120 giây là hết email trùng
- Viết rằng sau khi sửa không còn mất lời nhắc nào, hoặc lời nhắc bị mất được gửi lại tự động
- Viết rằng nhà cung cấp nhận idempotency key, hoặc nhóm đang dùng nó
- Nêu số bệnh nhân phàn nàn
- Viết rằng mẫu email đã thay đổi
