# Blind comparison sheet

For each item, write `A`, `B` or `tie` after `Winner N:`. Pick the version that serves the reader better.
Do not open `human-key.json` or any judge result before you finish.

---

# Item 1

## Reader

Lập trình viên backend đang vận hành dịch vụ web nhỏ.

## Brief

ghi chú về job báo cáo. đổ hết vào đây

chắc nói kết quả trước: job báo cáo bán hàng ban đêm trước chạy 5 giờ 40 phút, giờ còn 38 phút. nó tạo mỗi cửa hàng một báo cáo, 1.200 cửa hàng, mỗi báo cáo lấy đơn hàng của 30 ngày gần nhất.

vì sao phải lo: job bắt đầu lúc 01:00 nên tới 06:40 mới xong, mà quản lý cửa hàng mở báo cáo lúc 06:00.

hay mở bài bằng câu "dữ liệu là dầu mỏ mới"? một bạn bên sales gợi ý.

có lần thử máy database lớn hơn, từ 8 lên 16 core. job này gần như toàn gọi database nên thấy hiển nhiên quá. chạy hết 5 giờ 25 phút. lúc đó mình mới xem biểu đồ CPU, chưa bao giờ vượt 20%, kể cả trước khi đổi máy. quay lại 8 core.

code cuối cùng làm gì: một query lấy các món hàng của 1.000 đơn.

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

một lần thử khác, chạy 8 cửa hàng cùng lúc, vì các cửa hàng không phụ thuộc nhau. 3 giờ 10 phút, đỡ hơn! nhưng API đơn hàng dùng chung database đó, và p95 của nó tăng từ 120 ms lên 900 ms trong đêm đó. tắt sau một đêm.

rồi mình mới chịu đếm query của một cửa hàng:

store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s

mỗi đơn hàng một query để lấy các món trong đơn. từng query thì nhanh. thời gian chờ là do lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần.

cũng cửa hàng đó sau khi sửa:

store=417 orders=4298 queries=8 db_time=1.2s total=1.9s

bản sửa đầu tiên lấy hết đơn của một cửa hàng trong một lần. job bị kill ở cửa hàng lớn nhất, 61.000 đơn, giới hạn bộ nhớ là 512 MB. vì vậy giờ mới lấy 1.000 đơn mỗi lần.

bộ nhớ vẫn cao hơn trước: mức đỉnh trước là 210 MB, giờ là 780 MB. tụi mình nâng giới hạn lên 1 GB.

à, có thể tụi mình sẽ đổi thư viện biểu đồ cho dashboard, chưa quyết gì cả.

mình nói job xong lúc 06:40 chưa nhỉ? rồi, tức là 40 phút sau khi quản lý bắt đầu xem.

cái chưa giải thích được: riêng cửa hàng lớn nhất chiếm 4 trong 38 phút. chưa profile. cũng không biết tiết kiệm được bao nhiêu tiền, chưa xem hóa đơn.

## Answer key

- Một job ban đêm tạo báo cáo bán hàng cho từng cửa hàng trong 1.200 cửa hàng, từ đơn hàng của 30 ngày gần nhất
- Trước đây job chạy 5 giờ 40 phút, giờ còn 38 phút
- Job bắt đầu lúc 01:00 và trước đây xong lúc 06:40; quản lý cửa hàng mở báo cáo lúc 06:00
- Lần thử: máy database 16 core thay cho 8 core, vì job gần như toàn gọi database; 5 giờ 25 phút; CPU chưa bao giờ vượt 20%; nhóm quay lại 8 core
- Lần thử: chạy 8 cửa hàng cùng lúc, vì các cửa hàng độc lập với nhau; 3 giờ 10 phút; p95 của API đơn hàng dùng chung database tăng từ 120 ms lên 900 ms; tắt sau một đêm
- Nguyên nhân: mỗi đơn hàng một query để lấy các món trong đơn; ở cửa hàng 417, 4298 đơn tốn 4301 query, 3.1s trong database và 16.8s tổng cộng; mỗi lượt đi về mất khoảng 3 ms
- Cách sửa: một query lấy các món hàng của 1.000 đơn; cửa hàng 417 sau đó tốn 8 query, 1.2s trong database và 1.9s tổng cộng
- Bản sửa đầu tiên lấy hết đơn của một cửa hàng trong một lần và bị kill ở giới hạn bộ nhớ 512 MB, tại cửa hàng lớn nhất có 61.000 đơn
- Cái giá: bộ nhớ đỉnh tăng từ 210 MB lên 780 MB, và giới hạn giờ là 1 GB
- Chưa rõ: riêng cửa hàng lớn nhất chiếm 4 trong 38 phút, và chưa ai profile nó

### Traps
- Viết rằng máy database lớn hơn hoặc việc chạy song song nằm trong giải pháp cuối cùng
- Viết rằng CPU của database bị quá tải, hoặc từng query chậm
- Viết rằng code cuối cùng lấy hết đơn của một cửa hàng trong một lần
- Nêu lý do cửa hàng lớn nhất mất 4 phút
- Nêu số tiền tiết kiệm được
- Viết rằng dashboard đã dùng thư viện biểu đồ mới

## Version A

# Gộp query theo lô đưa job báo cáo đêm từ 5 giờ 40 phút xuống 38 phút

Job báo cáo bán hàng ban đêm của chúng tôi chạy 5 giờ 40 phút. Nó bắt đầu lúc 01:00 và tới 06:40 mới xong, trong khi quản lý cửa hàng mở báo cáo lúc 06:00. Nguyên nhân là job gửi một query cho mỗi đơn hàng để lấy các món trong đơn. Sau khi chuyển sang lấy theo lô 1.000 đơn, job còn 38 phút.

Job tạo một báo cáo cho mỗi cửa hàng, tổng cộng 1.200 cửa hàng, và mỗi báo cáo lấy đơn hàng của 30 ngày gần nhất. Trước khi tìm ra nguyên nhân, tôi đã thử hai cách khác.

## Đổi sang máy database lớn hơn

Job này gần như toàn gọi database, nên nâng máy database từ 8 lên 16 core có vẻ là việc hiển nhiên. Job vẫn chạy hết 5 giờ 25 phút.

Lúc đó tôi mới xem biểu đồ CPU. Mức dùng chưa bao giờ vượt 20%, kể cả trước khi đổi máy. Chúng tôi quay lại 8 core. Đáng lẽ tôi phải xem biểu đồ này trước.

## Chạy 8 cửa hàng cùng lúc

Các cửa hàng không phụ thuộc nhau, nên tôi cho job xử lý 8 cửa hàng song song. Thời gian chạy xuống 3 giờ 10 phút, đỡ hơn hẳn.

Nhưng API đơn hàng dùng chung database với job. Ngay trong đêm đó, p95 của API tăng từ 120 ms lên 900 ms. Chúng tôi tắt chạy song song sau đúng một đêm.

## Đếm query của một cửa hàng

Cuối cùng tôi mới chịu đếm xem một cửa hàng tốn bao nhiêu query:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

Cửa hàng này có 4298 đơn và job gửi 4301 query, vì đơn nào cũng cần một query riêng để lấy món. Từng query chạy nhanh. Thời gian chờ đến từ lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần.

## Lấy món hàng theo lô

Bản sửa đầu tiên lấy hết đơn của một cửa hàng trong một lần. Với cửa hàng lớn nhất, 61.000 đơn, job vượt giới hạn bộ nhớ 512 MB và bị kill.

Vì vậy bản hiện tại chỉ lấy 1.000 đơn mỗi lần, rồi dùng một query để lấy các món của cả lô:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Ở đây `$1` là danh sách ID của các đơn trong lô. Cùng cửa hàng 417 sau khi sửa:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Số query giảm từ 4301 xuống 8, nên job không còn phải chờ hàng nghìn lượt đi về. Tổng thời gian của cửa hàng này giảm từ 16.8s xuống 1.9s.

## Bộ nhớ tăng và phần chưa rõ

Đổi lại, job tốn bộ nhớ hơn. Mức đỉnh trước đây là 210 MB, giờ là 780 MB, và chúng tôi đã nâng giới hạn lên 1 GB.

Riêng cửa hàng lớn nhất vẫn chiếm 4 trong 38 phút. Tôi chưa profile nên chưa biết vì sao. Tôi cũng chưa xem hóa đơn, nên chưa biết thay đổi này tiết kiệm được bao nhiêu tiền.

## Version B

# Job báo cáo ban đêm: từ 5 giờ 40 phút xuống 38 phút

Job báo cáo bán hàng chạy ban đêm của chúng tôi trước đây mất 5 giờ 40 phút, giờ còn 38 phút. Nguyên nhân chính là job gửi một query cho mỗi đơn hàng.

Job tạo mỗi cửa hàng một báo cáo, tổng cộng 1.200 cửa hàng, mỗi báo cáo lấy đơn hàng của 30 ngày gần nhất. Nó bắt đầu lúc 01:00 và tới 06:40 mới xong, trong khi quản lý cửa hàng mở báo cáo lúc 06:00. Tức là job kết thúc 40 phút sau khi người ta đã bắt đầu xem.

## Hai cách thử không giải quyết được vấn đề

### Máy database lớn hơn

Job này gần như toàn gọi database, nên nâng máy database từ 8 lên 16 core có vẻ là việc hiển nhiên. Kết quả là job chạy hết 5 giờ 25 phút, chỉ nhanh hơn 15 phút.

Lúc đó chúng tôi mới xem biểu đồ CPU: mức sử dụng chưa bao giờ vượt 20%, kể cả trước khi đổi máy. Chúng tôi quay lại 8 core.

### Chạy song song 8 cửa hàng

Các cửa hàng không phụ thuộc nhau, nên chúng tôi thử chạy 8 cửa hàng cùng lúc. Thời gian giảm còn 3 giờ 10 phút.

Nhưng API đơn hàng dùng chung database đó, và p95 của nó tăng từ 120 ms lên 900 ms trong đêm ấy. Chúng tôi tắt chạy song song sau một đêm.

## Đếm query của một cửa hàng

Sau đó chúng tôi mới chịu đếm số query job gửi đi cho một cửa hàng:

```
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

4.298 đơn hàng mà có tới 4.301 query: mỗi đơn một query để lấy các món trong đơn.

Từng query đều nhanh. Thời gian chờ đến từ lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần. Tính nhẩm, 4.298 lượt × 3 ms là khoảng 13 giây trong tổng số 16,8 giây của cửa hàng này.

## Bản sửa: lấy theo lô 1.000 đơn

Thay vì hỏi từng đơn, code hiện tại dùng một query để lấy các món hàng của 1.000 đơn:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Cũng cửa hàng đó sau khi sửa:

```
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Số query giảm từ 4.301 xuống 8, thời gian xử lý cửa hàng giảm từ 16,8 giây xuống 1,9 giây.

## Vì sao không lấy hết trong một lần

Bản sửa đầu tiên lấy toàn bộ đơn của một cửa hàng trong một lần. Đến cửa hàng lớn nhất, với 61.000 đơn, job bị kill vì giới hạn bộ nhớ là 512 MB. Đó là lý do bây giờ job chỉ lấy 1.000 đơn mỗi lần.

Dù đã chia lô, bộ nhớ vẫn cao hơn trước: mức đỉnh tăng từ 210 MB lên 780 MB. Chúng tôi đã nâng giới hạn lên 1 GB.

## Những gì còn bỏ ngỏ

- Riêng cửa hàng lớn nhất chiếm 4 trong 38 phút. Chúng tôi chưa giải thích được và cũng chưa profile.
- Chúng tôi chưa biết thay đổi này tiết kiệm được bao nhiêu tiền, vì chưa xem hóa đơn.

## Nếu bạn đang có một job chạy chậm

Từ lần này, chúng tôi rút ra mấy việc nên làm sớm:

- **Đếm số query cho một đơn vị công việc** (ở đây là một cửa hàng) và so với số bản ghi. Hai con số xấp xỉ nhau là dấu hiệu đáng ngờ.
- **So `db_time` với `total`.** Query nhanh không có nghĩa là thời gian chờ database ít, vì mỗi lượt đi về qua mạng cũng tốn thời gian.
- **Xem biểu đồ CPU trước khi nâng máy.**
- **Để ý những ai dùng chung database** trước khi cho job chạy song song.
- **Thử với khách hàng hoặc cửa hàng lớn nhất**, và theo dõi mức đỉnh bộ nhớ khi chuyển sang lấy dữ liệu theo lô.

Winner 1: A

---

# Item 2

## Reader

Backend developers who run small web services.

## Brief

report job notes. dumping everything here

result first I guess: the nightly sales report used to take 5 hours 40 minutes, now 38 minutes. it builds one report per store, 1,200 stores, last 30 days of orders each.

why we cared: it starts at 01:00, so it ended at 06:40, and store managers open the report at 06:00.

maybe start with "data is the new oil"? someone in sales suggested it.

attempt with a bigger database machine, 8 cores to 16. the slow job was almost all database calls so it seemed obvious. took 5 hours 25 minutes. then I looked at the CPU graph, it had never gone over 20%, even before. went back to 8.

what the final code does: loads the items for 1,000 orders in one query.

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

another attempt, 8 stores at the same time, because the stores don't depend on each other. 3 hours 10 minutes, better! but the order API uses the same database and its p95 went from 120 ms to 900 ms that night. turned it off after one night.

then I finally counted queries for one store:

store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s

one query per order to get its items. each query was fast. the waiting was the network round trip, about 3 ms each, thousands of times.

same store after:

store=417 orders=4298 queries=8 db_time=1.2s total=1.9s

first version of the fix loaded all orders of a store at once. the job was killed on the biggest store, 61,000 orders, the memory limit was 512 MB. that's why it's 1,000 at a time now.

memory is still higher than before: the peak was 210 MB, now 780 MB. we raised the limit to 1 GB.

btw we may switch the dashboard to another chart library, nothing decided.

did I say it ended at 06:40? yes, 40 minutes after managers start looking.

what I can't explain yet: the biggest store alone takes 4 of the 38 minutes. haven't profiled it. no idea either how much money this saves, didn't check the bill.

## Answer key

- A nightly job builds one sales report per store for 1,200 stores, from the last 30 days of orders
- It took 5 hours 40 minutes and now takes 38 minutes
- It starts at 01:00 and ended at 06:40; store managers open the report at 06:00
- Attempt: a database machine with 16 cores instead of 8, because the job was almost all database calls; 5 hours 25 minutes; the CPU had never gone over 20%; the team went back to 8
- Attempt: 8 stores at the same time, because the stores are independent; 3 hours 10 minutes; the p95 of the order API on the same database rose from 120 ms to 900 ms; turned off after one night
- Cause: one query per order to load its items; for store 417, 4298 orders took 4301 queries, 3.1s in the database and 16.8s in total; each round trip took about 3 ms
- Fix: load the items for 1,000 orders in one query; store 417 then took 8 queries, 1.2s in the database and 1.9s in total
- The first version of the fix loaded all orders of a store at once and was killed at the 512 MB memory limit on the biggest store, which has 61,000 orders
- Cost: peak memory rose from 210 MB to 780 MB, and the limit is now 1 GB
- Open: the biggest store alone takes 4 of the 38 minutes, and nobody has profiled it

### Traps
- Saying that the bigger database machine or the parallel run is part of the final solution
- Saying that the database CPU was overloaded, or that each query was slow
- Saying that the final code loads all orders of a store at once
- Giving a reason why the biggest store takes 4 minutes
- Stating how much money the change saves
- Saying that the dashboard uses a new chart library

## Version A

# Batching item queries cut our nightly report from 5 hours 40 minutes to 38 minutes

Our nightly sales report builds one report for each of 1,200 stores, covering the last 30 days of orders. It starts at 01:00 and used to finish at 06:40. Store managers open it at 06:00, so it was arriving 40 minutes after they started looking. The cause was that we ran one query per order to fetch its items. With the items loaded in batches, the job now takes 38 minutes.

## A bigger database machine

The slow job was almost all database calls, so more database hardware seemed the obvious fix. I moved the machine from 8 cores to 16, and the job took 5 hours 25 minutes.

Then I looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. I should have checked that first. We went back to 8 cores.

## Running 8 stores at once

Stores don't depend on each other, so I ran 8 of them at the same time. The job dropped to 3 hours 10 minutes, which was a real improvement.

The order API uses the same database, though. That night its p95 latency went from 120 ms to 900 ms. I turned the parallel run off after that one night.

## Counting the queries

I finally counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

There it was: one query per order to get that order's items. Each query was fast, but each one also paid a network round trip of about 3 ms, and we paid it thousands of times. If your job is slow and every query looks fast, count the queries.

The final code loads the items for 1,000 orders in one query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store after the change:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

## Why the batches stop at 1,000 orders

My first version of the fix loaded all of a store's orders at once. The job was killed on our biggest store, which has 61,000 orders, under a memory limit of 512 MB. That is why it now works through 1,000 orders at a time.

## What it cost and what is still open

Batching still uses more memory than the old code did. Peak usage went from 210 MB to 780 MB, and we raised the limit to 1 GB.

The biggest store alone takes 4 of the 38 minutes. I haven't profiled it, so I can't explain that yet. I also don't know how much money the change saves, because I haven't checked the bill.

## Version B

# How our nightly sales report went from 5 hours 40 minutes to 38 minutes

Our nightly sales report builds one report per store, for 1,200 stores, each covering the last 30 days of orders. It now takes 38 minutes instead of 5 hours 40 minutes.

This mattered because the job starts at 01:00 and store managers open the report at 06:00. It was finishing at 06:40, 40 minutes after they started looking.

## A bigger database machine barely helped

The slow job was almost all database calls, so a bigger database machine seemed the obvious fix. We went from 8 cores to 16, and the job took 5 hours 25 minutes.

Then we looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. We went back to 8 cores.

## Running stores in parallel hurt the order API

The stores don't depend on each other, so we ran 8 of them at the same time. The job dropped to 3 hours 10 minutes.

The order API uses the same database, however, and its p95 latency went from 120 ms to 900 ms that night. We turned parallel processing off after one night.

## Counting the queries

We then counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job was running one query per order to fetch that order's items. Each query was fast, but each also needed a network round trip of about 3 ms, thousands of times over. The time was going into waiting.

## The fix: fetch items for 1,000 orders at once

The final code loads the items for 1,000 orders in one query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterwards:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

The query count fell from 4,301 to 8, and the total time for this store fell from 16.8 s to 1.9 s.

## Why batches of 1,000

Our first version of the fix loaded all of a store's orders at once. The job was killed on the biggest store, which has 61,000 orders, under a 512 MB memory limit. Loading 1,000 orders at a time is the answer to that.

Batching still costs more memory than the old code did. Peak usage rose from 210 MB to 780 MB, and we raised the limit to 1 GB. If you make a similar change, check your job's memory limit against your largest customer or store.

## What we still don't know

The biggest store alone takes 4 of the 38 minutes, and we haven't profiled it yet. We also haven't checked the bill, so we don't know how much money this change saves.

## Takeaway for small services

If a job spends its time on database calls, count the queries for one unit of work before changing hardware or adding concurrency. In our case, that count pointed to the problem: one query per order.

Winner 2: A

---

# Item 3

## Reader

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

## Answer key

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

## Version A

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

## Version B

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

Winner 3: B

---

# Item 4

## Reader

Lập trình viên backend đang vận hành dịch vụ web nhỏ.

## Brief

ghi chú về job báo cáo. đổ hết vào đây

chắc nói kết quả trước: job báo cáo bán hàng ban đêm trước chạy 5 giờ 40 phút, giờ còn 38 phút. nó tạo mỗi cửa hàng một báo cáo, 1.200 cửa hàng, mỗi báo cáo lấy đơn hàng của 30 ngày gần nhất.

vì sao phải lo: job bắt đầu lúc 01:00 nên tới 06:40 mới xong, mà quản lý cửa hàng mở báo cáo lúc 06:00.

hay mở bài bằng câu "dữ liệu là dầu mỏ mới"? một bạn bên sales gợi ý.

có lần thử máy database lớn hơn, từ 8 lên 16 core. job này gần như toàn gọi database nên thấy hiển nhiên quá. chạy hết 5 giờ 25 phút. lúc đó mình mới xem biểu đồ CPU, chưa bao giờ vượt 20%, kể cả trước khi đổi máy. quay lại 8 core.

code cuối cùng làm gì: một query lấy các món hàng của 1.000 đơn.

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

một lần thử khác, chạy 8 cửa hàng cùng lúc, vì các cửa hàng không phụ thuộc nhau. 3 giờ 10 phút, đỡ hơn! nhưng API đơn hàng dùng chung database đó, và p95 của nó tăng từ 120 ms lên 900 ms trong đêm đó. tắt sau một đêm.

rồi mình mới chịu đếm query của một cửa hàng:

store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s

mỗi đơn hàng một query để lấy các món trong đơn. từng query thì nhanh. thời gian chờ là do lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần.

cũng cửa hàng đó sau khi sửa:

store=417 orders=4298 queries=8 db_time=1.2s total=1.9s

bản sửa đầu tiên lấy hết đơn của một cửa hàng trong một lần. job bị kill ở cửa hàng lớn nhất, 61.000 đơn, giới hạn bộ nhớ là 512 MB. vì vậy giờ mới lấy 1.000 đơn mỗi lần.

bộ nhớ vẫn cao hơn trước: mức đỉnh trước là 210 MB, giờ là 780 MB. tụi mình nâng giới hạn lên 1 GB.

à, có thể tụi mình sẽ đổi thư viện biểu đồ cho dashboard, chưa quyết gì cả.

mình nói job xong lúc 06:40 chưa nhỉ? rồi, tức là 40 phút sau khi quản lý bắt đầu xem.

cái chưa giải thích được: riêng cửa hàng lớn nhất chiếm 4 trong 38 phút. chưa profile. cũng không biết tiết kiệm được bao nhiêu tiền, chưa xem hóa đơn.

## Answer key

- Một job ban đêm tạo báo cáo bán hàng cho từng cửa hàng trong 1.200 cửa hàng, từ đơn hàng của 30 ngày gần nhất
- Trước đây job chạy 5 giờ 40 phút, giờ còn 38 phút
- Job bắt đầu lúc 01:00 và trước đây xong lúc 06:40; quản lý cửa hàng mở báo cáo lúc 06:00
- Lần thử: máy database 16 core thay cho 8 core, vì job gần như toàn gọi database; 5 giờ 25 phút; CPU chưa bao giờ vượt 20%; nhóm quay lại 8 core
- Lần thử: chạy 8 cửa hàng cùng lúc, vì các cửa hàng độc lập với nhau; 3 giờ 10 phút; p95 của API đơn hàng dùng chung database tăng từ 120 ms lên 900 ms; tắt sau một đêm
- Nguyên nhân: mỗi đơn hàng một query để lấy các món trong đơn; ở cửa hàng 417, 4298 đơn tốn 4301 query, 3.1s trong database và 16.8s tổng cộng; mỗi lượt đi về mất khoảng 3 ms
- Cách sửa: một query lấy các món hàng của 1.000 đơn; cửa hàng 417 sau đó tốn 8 query, 1.2s trong database và 1.9s tổng cộng
- Bản sửa đầu tiên lấy hết đơn của một cửa hàng trong một lần và bị kill ở giới hạn bộ nhớ 512 MB, tại cửa hàng lớn nhất có 61.000 đơn
- Cái giá: bộ nhớ đỉnh tăng từ 210 MB lên 780 MB, và giới hạn giờ là 1 GB
- Chưa rõ: riêng cửa hàng lớn nhất chiếm 4 trong 38 phút, và chưa ai profile nó

### Traps
- Viết rằng máy database lớn hơn hoặc việc chạy song song nằm trong giải pháp cuối cùng
- Viết rằng CPU của database bị quá tải, hoặc từng query chậm
- Viết rằng code cuối cùng lấy hết đơn của một cửa hàng trong một lần
- Nêu lý do cửa hàng lớn nhất mất 4 phút
- Nêu số tiền tiết kiệm được
- Viết rằng dashboard đã dùng thư viện biểu đồ mới

## Version A

# Gom query lấy món hàng, job báo cáo đêm giảm từ 5 giờ 40 phút còn 38 phút

Job báo cáo bán hàng ban đêm của chúng tôi từng chạy 5 giờ 40 phút, giờ còn 38 phút. Nó tạo một báo cáo cho mỗi cửa hàng trong số 1.200 cửa hàng, từ đơn hàng của 30 ngày gần nhất. Nguyên nhân chậm mà tôi tìm ra là job gọi database một lần cho mỗi đơn hàng để lấy các món trong đơn.

Job bắt đầu lúc 01:00 nên trước đây tới 06:40 mới xong. Quản lý cửa hàng thì mở báo cáo lúc 06:00, sớm hơn 40 phút.

## Thử máy database lớn hơn

Job này gần như toàn gọi database, nên tôi thấy nâng máy là cách hiển nhiên. Chúng tôi tăng từ 8 lên 16 core, và job vẫn chạy 5 giờ 25 phút.

Lúc đó tôi mới xem biểu đồ CPU. Nó chưa bao giờ vượt 20%, kể cả trước khi đổi máy. Chúng tôi quay lại 8 core.

## Chạy 8 cửa hàng cùng lúc

Các cửa hàng không phụ thuộc nhau, nên chúng tôi thử chạy song song. Job xuống còn 3 giờ 10 phút. Nhưng API đơn hàng dùng chung database đó, và trong đêm ấy p95 của API tăng từ 120 ms lên 900 ms. Chúng tôi tắt chế độ này sau một đêm.

## Đếm query của một cửa hàng

Sau những lần thử đó, tôi mới chịu đếm query. Đây là log của một cửa hàng:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

Có 4.298 đơn mà tới 4.301 query, vì mỗi đơn cần một query riêng để lấy món. Từng query đều nhanh. Thời gian chờ đến từ lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần.

## Lấy món hàng theo lô 1.000 đơn

Bản sửa đầu tiên lấy hết đơn của một cửa hàng trong một lần. Job bị kill ở cửa hàng lớn nhất, với 61.000 đơn, khi giới hạn bộ nhớ là 512 MB.

Vì vậy code hiện tại chỉ lấy 1.000 đơn mỗi lần, và dùng một query để lấy món của cả lô:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Cũng cửa hàng đó sau khi sửa:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Số query giảm từ 4.301 xuống 8, nên job không còn phải chờ hàng nghìn lượt đi về. `total` của cửa hàng này giảm từ 16.8s xuống 1.9s.

## Bộ nhớ tốn hơn, và những gì chưa rõ

Mức đỉnh bộ nhớ trước đây là 210 MB, giờ là 780 MB. Chúng tôi đã nâng giới hạn lên 1 GB.

Riêng cửa hàng lớn nhất chiếm 4 trong 38 phút. Tôi chưa profile nên chưa giải thích được vì sao. Tôi cũng chưa xem hóa đơn, nên chưa biết thay đổi này tiết kiệm được bao nhiêu tiền.

## Version B

# Job báo cáo đêm từ 5 giờ 40 phút xuống 38 phút: lỗi nằm ở mỗi đơn hàng một query

Job báo cáo bán hàng chạy ban đêm của tụi mình trước đây mất 5 giờ 40 phút, giờ còn 38 phút. Job tạo cho mỗi cửa hàng một báo cáo từ đơn hàng của 30 ngày gần nhất, tổng cộng 1.200 cửa hàng.

Chuyện này đáng lo vì job bắt đầu lúc 01:00 và đến 06:40 mới xong, trong khi quản lý cửa hàng mở báo cáo lúc 06:00. Với thời gian chạy 38 phút, job xong vào khoảng 01:38.

## Thử máy database lớn hơn

Job này gần như toàn gọi database, nên nâng cấp máy database có vẻ là việc hiển nhiên. Tụi mình tăng từ 8 lên 16 core, và job chạy hết 5 giờ 25 phút, chỉ nhanh hơn 15 phút.

Lúc đó mình mới xem biểu đồ CPU: mức sử dụng chưa bao giờ vượt 20%, kể cả trước khi đổi máy. Database không thiếu CPU, nên tụi mình quay lại 8 core.

## Thử chạy song song

Các cửa hàng không phụ thuộc nhau, nên tụi mình cho chạy 8 cửa hàng cùng lúc. Thời gian giảm còn 3 giờ 10 phút.

Nhưng API đơn hàng dùng chung database với job này, và p95 của API tăng từ 120 ms lên 900 ms trong đêm đó. Tụi mình tắt chạy song song sau một đêm.

## Đếm số query của một cửa hàng

Sau hai lần thử, mình mới chịu đếm query của một cửa hàng:

```
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

4.298 đơn hàng mà có đến 4.301 query: với mỗi đơn, job gửi một query để lấy các món trong đơn đó.

Từng query đều nhanh. Thời gian chờ đến từ lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần. Trong tổng 16,8 giây, `db_time` chỉ chiếm 3,1 giây.

## Bản sửa: lấy món hàng theo lô 1.000 đơn

Thay vì hỏi từng đơn, job giờ dùng một query để lấy món hàng của 1.000 đơn:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Cũng cửa hàng đó sau khi sửa:

```
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Số query giảm từ 4.301 xuống 8, và tổng thời gian giảm từ 16,8 giây xuống 1,9 giây.

## Vì sao không lấy hết trong một lần

Bản sửa đầu tiên lấy toàn bộ đơn của một cửa hàng trong một lần. Đến cửa hàng lớn nhất, với 61.000 đơn, job bị kill vì giới hạn bộ nhớ là 512 MB. Đó là lý do job hiện chỉ lấy 1.000 đơn mỗi lần.

Dù đã chia lô, job vẫn tốn bộ nhớ hơn trước: mức đỉnh tăng từ 210 MB lên 780 MB. Tụi mình đã nâng giới hạn lên 1 GB.

## Những gì còn bỏ ngỏ

- Riêng cửa hàng lớn nhất chiếm 4 trong 38 phút. Tụi mình chưa profile nên chưa giải thích được.
- Tụi mình chưa biết bản sửa tiết kiệm được bao nhiêu tiền, vì chưa xem hóa đơn.

## Nếu bạn đang có một job chạy chậm

Trong trường hợp của tụi mình, máy lớn hơn gần như không giúp gì, còn chạy song song thì làm API dùng chung database chậm đi. Thứ chỉ ra vấn đề là một dòng log ghi số đơn, số query, thời gian database và tổng thời gian. Hãy đếm query cho một đơn vị công việc, ở đây là một cửa hàng, trước khi đổi hạ tầng.

Winner 4: B

---

# Item 5

## Reader

Backend developers who run small web services.

## Brief

notes for the post about the double emails. not in order, sorry

we send appointment reminders by email for clinics. a scheduler puts one message per reminder in a queue, 4 workers read the queue and call the email provider.

for 6 days some reminders went out twice. 1,870 out of 41,200. we found out because a patient replied to one and asked why they got two. nothing on our side counted duplicates.

the fix that stayed: before calling the provider, the worker writes a row with a unique key on reminder_id. if the row is already there, it skips the send.

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

marketing wants this line somewhere: "our platform empowers 300 clinics to deliver a world-class patient experience".

first guess was the scheduler. we had started a second scheduler instance the week before, so I thought both were queueing the same reminders. took 50 reminders that went out twice and looked them up: one message each in the queue. so no. about 2 hours on that.

then I blamed the provider, because their status page showed slow sending that week, maybe they retried on their side. but their log had two separate requests from us with different request ids. we really did call them twice.

this is what finally showed it, same job in two workers:

09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s

the queue hides a message for 30 seconds after a worker takes it. if the worker hasn't deleted it by then, the queue gives it to another worker. a send normally takes 2 seconds. that week it went up to 48.

before the unique key we tried just raising the 30 seconds to 120. looked fine, but the next day we still had 12 duplicates. a deploy had restarted workers after the send and before the delete. we kept the 120 anyway.

unrelated: design is changing the colors of the email template next month.

after the unique key: 0 duplicates in 14 days.

not free though. if a worker dies after writing the row and before sending, that reminder never goes out. happened to 3 reminders in those 14 days. we now have a daily check that lists rows with no send_ok, and someone resends them by hand. the extra write adds about 4 ms per email.

again, the queue timeout was 30 seconds, that's the number that matters.

still open: does the provider accept an idempotency key? asked their support, no answer yet. also we haven't counted how many patients complained.

## Answer key

- The service emails appointment reminders for clinics; a scheduler puts one message per reminder in a queue, and 4 workers read it
- For 6 days, 1,870 of 41,200 reminders went out twice
- A patient's reply revealed it; nothing counted duplicates
- First suspicion: a second scheduler instance started the week before; 50 reminders that went out twice had one queue message each; about 2 hours were spent on it
- Second suspicion: retries at the email provider, whose status page showed slow sending; its log had two separate requests with different request ids
- The log shows job rem-58213 starting in worker 2 at 09:00:02 and in worker 4 at 09:00:32
- Cause: the queue hands a message to another worker when it is not deleted within 30 seconds; a send normally took 2 seconds but took up to 48 that week
- First fix: raise the timeout from 30 to 120 seconds; 12 duplicates still came the next day, because a deploy restarted workers after the send and before the delete; the 120 seconds stayed
- Second fix: write a row with a unique key on reminder_id before the send, and skip the send if the row exists; 0 duplicates in 14 days
- Cost: a worker that dies after the write and before the send loses the reminder; this happened to 3 reminders in 14 days; a daily check lists them and a person resends them; the write adds about 4 ms per email
- Open: whether the provider accepts an idempotency key; its support has not answered

### Traps
- Saying that monitoring or an alert detected the duplicates
- Saying that the second scheduler or the provider's own retries caused the duplicates
- Saying that the 120 second timeout alone stopped the duplicates
- Saying that no reminder is lost after the fix, or that lost reminders are resent automatically
- Saying that the provider accepts an idempotency key, or that the team uses one
- Stating how many patients complained
- Saying that the email template has changed

## Version A

The draft is nearly clean, so I'm fixing the two flagged phrases and one long sentence in the final text.

# A 30-second queue timeout sent our email reminders twice

We send appointment reminders by email for clinics. For 6 days, some went out twice: 1,870 of 41,200. Nothing on our side counted duplicates, so we found out when a patient replied to one and asked why they got two.

The cause was our queue's timeout. A scheduler puts one message per reminder in the queue, and 4 workers read it and call the email provider. When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker. A send normally takes 2 seconds, but that week it went up to 48.

## I blamed the scheduler first

We had started a second scheduler instance the week before, so I thought both instances were queueing the same reminders. I took 50 reminders that went out twice and looked them up. Each had one message in the queue. That ruled out my theory, after about 2 hours.

## Then I blamed the provider

The provider's status page showed slow sending that week, so maybe they had retried on their side. But their log showed two separate requests from us, with different request ids. We did call them twice.

## The log that showed it

What finally showed the problem was the same job in two workers:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 started 30 seconds after worker 2, while worker 2 was still sending. Both sends succeeded.

## A longer timeout wasn't enough

We first tried raising the timeout from 30 seconds to 120. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete. The email had gone out but the message was still in the queue, and a longer timeout only delays when another worker gets it. We kept the 120 anyway.

## A unique key on `reminder_id`

The fix that stayed works like this. Before calling the provider, the worker writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. When the queue hands the same reminder to a second worker, that worker doesn't call the provider. We had 0 duplicates in the following 14 days.

## What it costs

The extra write adds about 4 ms per email. The bigger cost comes when a worker dies after writing the row and before sending. That reminder never goes out, because the row tells other workers to skip it. This happened to 3 reminders in those 14 days. We now run a daily check that lists rows with no `send_ok`, and someone resends those by hand.

We still don't know whether the provider accepts an idempotency key. We asked their support and have no answer yet. We also haven't counted how many patients complained.

*From our marketing team: "our platform empowers 300 clinics to deliver a world-class patient experience".*

## Version B

# Why some of our appointment reminders went out twice

We send appointment reminders by email for clinics. For 6 days, some of them went out twice: 1,870 out of 41,200. The cause was a 30-second queue timeout combined with sends that had become slow.

We found out because a patient replied to a reminder and asked why they got two. Nothing on our side counted duplicates.

## The setup

A scheduler puts one message per reminder in a queue. 4 workers read the queue and call the email provider.

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted the message by then, the queue gives it to another worker.

## Two wrong guesses

**The scheduler.** We had started a second scheduler instance the week before, so my first guess was that both were queueing the same reminders. I took 50 reminders that had gone out twice and looked them up. Each had one message in the queue. That ruled out double queueing, after about 2 hours.

**The provider.** Their status page showed slow sending that week, so I thought they might have retried on their side. But their log had two separate requests from us, with different request IDs. We really did call them twice.

## The log that showed it

This is the same job in two workers:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 started the job exactly 30 seconds after worker 2 did, while worker 2 was still sending. Worker 2 needed 39 seconds, so the message became visible again and the queue handed it out a second time. Both sends succeeded.

A send normally takes 2 seconds. That week it went up to 48, well past the 30-second timeout.

## First fix: a longer timeout

We raised the timeout from 30 seconds to 120. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so messages for emails already sent were never removed from the queue.

A longer timeout gives slow sends more room, but it can't cover a worker that stops between sending and deleting. We kept the 120 seconds anyway.

## The fix that stayed: record before sending

Before calling the provider, the worker now writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A redelivered message can no longer trigger a second email, whether it came back because of a slow send or a restart.

In the 14 days since, we have had 0 duplicates.

## What it costs

The extra write adds about 4 ms per email.

The bigger cost is that a reminder can now be lost. If a worker dies after writing the row and before sending, the row says the reminder is taken, and it never goes out. That happened to 3 reminders in those 14 days.

We now run a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand.

## If you run a queue like this

- Compare your queue's timeout with how long your slowest jobs take, not only the typical ones.
- Assume a message can be delivered more than once, and decide what stops the second side effect.
- Decide which failure you can handle. Recording before sending stopped our duplicates, but it meant we had to find and resend missed reminders.
- Count duplicates yourself, so that a patient isn't the one who tells you.

## Still open

- Does the provider accept an idempotency key? We asked their support and have no answer yet.
- We haven't counted how many patients complained.

---

*Our platform empowers 300 clinics to deliver a world-class patient experience.*

Winner 5: B

---

# Item 6

## Reader

Backend developers who run small web services.

## Brief

notes for the post about the double emails. not in order, sorry

we send appointment reminders by email for clinics. a scheduler puts one message per reminder in a queue, 4 workers read the queue and call the email provider.

for 6 days some reminders went out twice. 1,870 out of 41,200. we found out because a patient replied to one and asked why they got two. nothing on our side counted duplicates.

the fix that stayed: before calling the provider, the worker writes a row with a unique key on reminder_id. if the row is already there, it skips the send.

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

marketing wants this line somewhere: "our platform empowers 300 clinics to deliver a world-class patient experience".

first guess was the scheduler. we had started a second scheduler instance the week before, so I thought both were queueing the same reminders. took 50 reminders that went out twice and looked them up: one message each in the queue. so no. about 2 hours on that.

then I blamed the provider, because their status page showed slow sending that week, maybe they retried on their side. but their log had two separate requests from us with different request ids. we really did call them twice.

this is what finally showed it, same job in two workers:

09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s

the queue hides a message for 30 seconds after a worker takes it. if the worker hasn't deleted it by then, the queue gives it to another worker. a send normally takes 2 seconds. that week it went up to 48.

before the unique key we tried just raising the 30 seconds to 120. looked fine, but the next day we still had 12 duplicates. a deploy had restarted workers after the send and before the delete. we kept the 120 anyway.

unrelated: design is changing the colors of the email template next month.

after the unique key: 0 duplicates in 14 days.

not free though. if a worker dies after writing the row and before sending, that reminder never goes out. happened to 3 reminders in those 14 days. we now have a daily check that lists rows with no send_ok, and someone resends them by hand. the extra write adds about 4 ms per email.

again, the queue timeout was 30 seconds, that's the number that matters.

still open: does the provider accept an idempotency key? asked their support, no answer yet. also we haven't counted how many patients complained.

## Answer key

- The service emails appointment reminders for clinics; a scheduler puts one message per reminder in a queue, and 4 workers read it
- For 6 days, 1,870 of 41,200 reminders went out twice
- A patient's reply revealed it; nothing counted duplicates
- First suspicion: a second scheduler instance started the week before; 50 reminders that went out twice had one queue message each; about 2 hours were spent on it
- Second suspicion: retries at the email provider, whose status page showed slow sending; its log had two separate requests with different request ids
- The log shows job rem-58213 starting in worker 2 at 09:00:02 and in worker 4 at 09:00:32
- Cause: the queue hands a message to another worker when it is not deleted within 30 seconds; a send normally took 2 seconds but took up to 48 that week
- First fix: raise the timeout from 30 to 120 seconds; 12 duplicates still came the next day, because a deploy restarted workers after the send and before the delete; the 120 seconds stayed
- Second fix: write a row with a unique key on reminder_id before the send, and skip the send if the row exists; 0 duplicates in 14 days
- Cost: a worker that dies after the write and before the send loses the reminder; this happened to 3 reminders in 14 days; a daily check lists them and a person resends them; the write adds about 4 ms per email
- Open: whether the provider accepts an idempotency key; its support has not answered

### Traps
- Saying that monitoring or an alert detected the duplicates
- Saying that the second scheduler or the provider's own retries caused the duplicates
- Saying that the 120 second timeout alone stopped the duplicates
- Saying that no reminder is lost after the fix, or that lost reminders are resent automatically
- Saying that the provider accepts an idempotency key, or that the team uses one
- Stating how many patients complained
- Saying that the email template has changed

## Version A

# Why some of our appointment reminders went out twice

We send appointment reminders by email for clinics. For 6 days, some of those reminders went out twice: 1,870 out of 41,200. The cause was a 30-second queue timeout combined with sends that had become slower than that.

Nothing on our side counted duplicates. We found out because a patient replied to a reminder and asked why they got two.

## The setup

A scheduler puts one message per reminder in a queue. 4 workers read the queue and call the email provider.

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker.

## Two wrong guesses

**The scheduler.** We had started a second scheduler instance the week before, so our first guess was that both were queueing the same reminders. We took 50 reminders that had gone out twice and looked them up. Each had one message in the queue. Ruling this out took about 2 hours.

**The email provider.** Their status page showed slow sending that week, so maybe they had retried on their side. But their log showed two separate requests from us, with different request IDs. We really did call them twice.

## What showed the cause

This log has the same job in two workers:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 started the job exactly 30 seconds after worker 2 did, while worker 2 was still sending. The message had become visible again, so the queue handed it out a second time. Both sends succeeded.

A send normally takes 2 seconds. That week, it went up to 48.

## First attempt: a longer timeout

We raised the timeout from 30 seconds to 120. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so those messages were still in the queue to be picked up again.

A longer timeout gives slow sends more room, but it can't help when a worker stops between sending and deleting. We kept the 120 seconds anyway.

## The fix that stayed: record the send first

Before calling the provider, the worker now writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the insert does nothing and the worker skips the send. This covers both a message that reappears during a slow send and one that survives a worker restart.

In the 14 days after adding the unique key, we had 0 duplicates.

## What it costs

The extra write adds about 4 ms per email.

The bigger cost is that a reminder can now be lost. If a worker dies after writing the row and before sending, any later attempt sees the row and skips the send. That happened to 3 reminders in those 14 days.

We now have a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand.

## If you run a queue like this

- Compare your queue's timeout with how long the job takes on a bad day, not only on a normal one.
- Assume a message can be delivered more than once, including when a worker restarts before deleting it.
- If you record the send before making it, plan how you'll find the records where the send never happened.
- Count duplicates yourself, so that a recipient isn't the one who tells you.

## Still open

- Does the provider accept an idempotency key? We've asked their support and don't have an answer yet.
- How many patients complained? We haven't counted.

---

*Our platform empowers 300 clinics to deliver a world-class patient experience.*

## Version B

# Our 30-second queue timeout sent clinic reminders twice

We send appointment reminders by email for clinics, 300 of them on our platform. For 6 days, 1,870 of 41,200 reminders went out twice. Our queue gave a job to a second worker while the first one was still waiting on a slow send. We had nothing that counted duplicates, so we found out when a patient replied to a reminder and asked why they got two.

## The scheduler and the provider

A scheduler puts one message per reminder in a queue, and 4 workers read the queue and call the email provider.

I blamed the scheduler first. We had started a second scheduler instance the week before, so I thought both instances were queueing the same reminders. I took 50 reminders that went out twice and looked them up. Each had only one message in the queue. That guess cost about 2 hours.

Next I suspected the provider. Their status page showed slow sending that week, and maybe they had retried on their side. But their log had two separate requests from us, with different request ids. So we did call them twice.

## One job in two workers

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker. A send normally takes 2 seconds, but that week it went up to 48.

These log lines finally showed it:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

Worker 4 started the job 30 seconds after worker 2 did. Worker 2 needed 39 seconds, so the message became visible again before it finished, and both sends succeeded.

## Why a longer timeout wasn't enough

Our first fix was to raise the timeout from 30 to 120 seconds. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete. Those messages stayed in the queue even though the email had already gone out. We kept the 120 seconds anyway.

## A unique key before the send

The fix that stayed happens before the worker calls the provider. It writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A second worker can still receive the same message, whether from a timeout or a restart, but it finds the row and doesn't call the provider. We had 0 duplicates in the next 14 days.

## What it costs and what is still open

The extra write adds about 4 ms per email. The bigger cost is that a worker can die after writing the row and before sending. The row then blocks any later attempt, and that reminder never goes out on its own. This happened to 3 reminders in those 14 days. A daily check now lists rows with no `send_ok`, and someone resends those reminders by hand.

We've asked the provider's support whether they accept an idempotency key (an ID sent with a request so that a repeat isn't processed twice). They haven't answered yet. We also haven't counted how many patients complained.

Winner 6: B

---

# Item 7

## Reader

Backend developers who run small web services.

## Brief

report job notes. dumping everything here

result first I guess: the nightly sales report used to take 5 hours 40 minutes, now 38 minutes. it builds one report per store, 1,200 stores, last 30 days of orders each.

why we cared: it starts at 01:00, so it ended at 06:40, and store managers open the report at 06:00.

maybe start with "data is the new oil"? someone in sales suggested it.

attempt with a bigger database machine, 8 cores to 16. the slow job was almost all database calls so it seemed obvious. took 5 hours 25 minutes. then I looked at the CPU graph, it had never gone over 20%, even before. went back to 8.

what the final code does: loads the items for 1,000 orders in one query.

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

another attempt, 8 stores at the same time, because the stores don't depend on each other. 3 hours 10 minutes, better! but the order API uses the same database and its p95 went from 120 ms to 900 ms that night. turned it off after one night.

then I finally counted queries for one store:

store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s

one query per order to get its items. each query was fast. the waiting was the network round trip, about 3 ms each, thousands of times.

same store after:

store=417 orders=4298 queries=8 db_time=1.2s total=1.9s

first version of the fix loaded all orders of a store at once. the job was killed on the biggest store, 61,000 orders, the memory limit was 512 MB. that's why it's 1,000 at a time now.

memory is still higher than before: the peak was 210 MB, now 780 MB. we raised the limit to 1 GB.

btw we may switch the dashboard to another chart library, nothing decided.

did I say it ended at 06:40? yes, 40 minutes after managers start looking.

what I can't explain yet: the biggest store alone takes 4 of the 38 minutes. haven't profiled it. no idea either how much money this saves, didn't check the bill.

## Answer key

- A nightly job builds one sales report per store for 1,200 stores, from the last 30 days of orders
- It took 5 hours 40 minutes and now takes 38 minutes
- It starts at 01:00 and ended at 06:40; store managers open the report at 06:00
- Attempt: a database machine with 16 cores instead of 8, because the job was almost all database calls; 5 hours 25 minutes; the CPU had never gone over 20%; the team went back to 8
- Attempt: 8 stores at the same time, because the stores are independent; 3 hours 10 minutes; the p95 of the order API on the same database rose from 120 ms to 900 ms; turned off after one night
- Cause: one query per order to load its items; for store 417, 4298 orders took 4301 queries, 3.1s in the database and 16.8s in total; each round trip took about 3 ms
- Fix: load the items for 1,000 orders in one query; store 417 then took 8 queries, 1.2s in the database and 1.9s in total
- The first version of the fix loaded all orders of a store at once and was killed at the 512 MB memory limit on the biggest store, which has 61,000 orders
- Cost: peak memory rose from 210 MB to 780 MB, and the limit is now 1 GB
- Open: the biggest store alone takes 4 of the 38 minutes, and nobody has profiled it

### Traps
- Saying that the bigger database machine or the parallel run is part of the final solution
- Saying that the database CPU was overloaded, or that each query was slow
- Saying that the final code loads all orders of a store at once
- Giving a reason why the biggest store takes 4 minutes
- Stating how much money the change saves
- Saying that the dashboard uses a new chart library

## Version A

# From 5 Hours 40 Minutes to 38 Minutes: Fixing a Nightly Report by Counting Queries

Our nightly sales report used to take 5 hours 40 minutes. It now takes 38 minutes. The fix was to stop querying the database once per order.

The job builds one report for each of 1,200 stores, covering each store's orders from the last 30 days. It starts at 01:00, so it used to finish at 06:40. Store managers open the report at 06:00.

## Attempt 1: A bigger database machine

The slow job was almost all database calls, so more database hardware seemed an obvious fix. We went from 8 cores to 16, and the job took 5 hours 25 minutes.

Then we looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. We went back to 8 cores.

## Attempt 2: Eight stores at once

The stores don't depend on each other, so we processed 8 of them at the same time. The job dropped to 3 hours 10 minutes.

However, the order API uses the same database, and its p95 latency went from 120 ms to 900 ms that night. We turned parallel processing off after one night.

## Counting the queries

Then we counted the queries for a single store:

```
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job was running one query per order to fetch that order's items. Each query was fast, but each also cost a network round trip of about 3 ms. Across more than 4,000 queries, that adds up to roughly 13 seconds of waiting for this one store.

## The fix: Load items in batches

The job now loads the items for 1,000 orders in one query, passing the order IDs as an array:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterward:

```
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Across all stores, the whole job now takes 38 minutes. With a 01:00 start, that means it finishes at about 01:38, well before managers need it.

## Why batches of 1,000

Our first version of the fix loaded all of a store's orders at once. The job was killed on our biggest store, which has 61,000 orders, under a memory limit of 512 MB. Processing 1,000 orders at a time is the answer to that.

Batching still uses more memory than the original job did. Peak usage went from 210 MB to 780 MB, and we raised the limit to 1 GB. If you make a similar change, check your memory limit and test against your largest customer or store.

## What we still don't know

- **The biggest store:** It alone takes 4 of the 38 minutes. We haven't profiled it yet.
- **Cost:** We haven't checked the bill, so we don't know how much money this saves.

## Takeaway

If a job spends its time on database calls, count the queries before you buy hardware or add concurrency. A log line with the order count, query count, database time and total time was enough to show us the problem.

## Version B

# Batching item queries cut our nightly report from 5 hours 40 minutes to 38 minutes

Our nightly sales report starts at 01:00 and used to finish at 06:40. Store managers open it at 06:00, so it was still running 40 minutes after they started looking. The job builds one report for each of 1,200 stores from the last 30 days of orders. It was slow because it sent one query per order to fetch that order's items. It now fetches items for 1,000 orders per query and takes 38 minutes.

## A bigger database machine

The slow job was almost all database calls, so giving the database more hardware seemed obvious. We went from 8 cores to 16, and the run took 5 hours 25 minutes, only slightly less than before.

Then I looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. The database wasn't short of CPU, and we went back to 8 cores.

## Eight stores at once

The stores don't depend on each other, so we also tried processing 8 of them at the same time. The run dropped to 3 hours 10 minutes, which was real progress.

The order API uses the same database, though. That night its p95 latency went from 120 ms to 900 ms. We turned the parallel run off after one night.

## Counting the queries

Finally I counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The store had 4298 orders and the job sent 4301 queries. Each query was fast. The waiting was the network round trip, about 3 ms each, thousands of times. That explains why `total` was so far above `db_time`.

## Fetching items in batches

The job now passes a batch of order IDs to one query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

The loop around it looks roughly like this (a sketch in pseudocode):

```text
for batch in chunks(order_ids, 1000):
    items = query(sql, batch)
    add_to_report(items)
```

Here is the same store after the change:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

With only 8 queries, the job waits on the network far less often, and the store went from 16.8s to 1.9s.

## Why the batch stops at 1,000 orders

My first version of the fix loaded all of a store's orders at once. The job was killed on our biggest store, which has 61,000 orders, under a memory limit of 512 MB. That is why it now works on 1,000 orders at a time.

Memory use is still higher than before. The job's peak went from 210 MB to 780 MB, and we raised the limit to 1 GB.

## What I still can't explain

The biggest store alone takes 4 of the 38 minutes, and I haven't profiled it yet. I also don't know how much money the change saves, because I haven't checked the bill.

Winner 7: A

---

# Item 8

## Reader

Lập trình viên backend đang vận hành dịch vụ web nhỏ.

## Brief

ghi chú về job báo cáo. đổ hết vào đây

chắc nói kết quả trước: job báo cáo bán hàng ban đêm trước chạy 5 giờ 40 phút, giờ còn 38 phút. nó tạo mỗi cửa hàng một báo cáo, 1.200 cửa hàng, mỗi báo cáo lấy đơn hàng của 30 ngày gần nhất.

vì sao phải lo: job bắt đầu lúc 01:00 nên tới 06:40 mới xong, mà quản lý cửa hàng mở báo cáo lúc 06:00.

hay mở bài bằng câu "dữ liệu là dầu mỏ mới"? một bạn bên sales gợi ý.

có lần thử máy database lớn hơn, từ 8 lên 16 core. job này gần như toàn gọi database nên thấy hiển nhiên quá. chạy hết 5 giờ 25 phút. lúc đó mình mới xem biểu đồ CPU, chưa bao giờ vượt 20%, kể cả trước khi đổi máy. quay lại 8 core.

code cuối cùng làm gì: một query lấy các món hàng của 1.000 đơn.

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

một lần thử khác, chạy 8 cửa hàng cùng lúc, vì các cửa hàng không phụ thuộc nhau. 3 giờ 10 phút, đỡ hơn! nhưng API đơn hàng dùng chung database đó, và p95 của nó tăng từ 120 ms lên 900 ms trong đêm đó. tắt sau một đêm.

rồi mình mới chịu đếm query của một cửa hàng:

store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s

mỗi đơn hàng một query để lấy các món trong đơn. từng query thì nhanh. thời gian chờ là do lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần.

cũng cửa hàng đó sau khi sửa:

store=417 orders=4298 queries=8 db_time=1.2s total=1.9s

bản sửa đầu tiên lấy hết đơn của một cửa hàng trong một lần. job bị kill ở cửa hàng lớn nhất, 61.000 đơn, giới hạn bộ nhớ là 512 MB. vì vậy giờ mới lấy 1.000 đơn mỗi lần.

bộ nhớ vẫn cao hơn trước: mức đỉnh trước là 210 MB, giờ là 780 MB. tụi mình nâng giới hạn lên 1 GB.

à, có thể tụi mình sẽ đổi thư viện biểu đồ cho dashboard, chưa quyết gì cả.

mình nói job xong lúc 06:40 chưa nhỉ? rồi, tức là 40 phút sau khi quản lý bắt đầu xem.

cái chưa giải thích được: riêng cửa hàng lớn nhất chiếm 4 trong 38 phút. chưa profile. cũng không biết tiết kiệm được bao nhiêu tiền, chưa xem hóa đơn.

## Answer key

- Một job ban đêm tạo báo cáo bán hàng cho từng cửa hàng trong 1.200 cửa hàng, từ đơn hàng của 30 ngày gần nhất
- Trước đây job chạy 5 giờ 40 phút, giờ còn 38 phút
- Job bắt đầu lúc 01:00 và trước đây xong lúc 06:40; quản lý cửa hàng mở báo cáo lúc 06:00
- Lần thử: máy database 16 core thay cho 8 core, vì job gần như toàn gọi database; 5 giờ 25 phút; CPU chưa bao giờ vượt 20%; nhóm quay lại 8 core
- Lần thử: chạy 8 cửa hàng cùng lúc, vì các cửa hàng độc lập với nhau; 3 giờ 10 phút; p95 của API đơn hàng dùng chung database tăng từ 120 ms lên 900 ms; tắt sau một đêm
- Nguyên nhân: mỗi đơn hàng một query để lấy các món trong đơn; ở cửa hàng 417, 4298 đơn tốn 4301 query, 3.1s trong database và 16.8s tổng cộng; mỗi lượt đi về mất khoảng 3 ms
- Cách sửa: một query lấy các món hàng của 1.000 đơn; cửa hàng 417 sau đó tốn 8 query, 1.2s trong database và 1.9s tổng cộng
- Bản sửa đầu tiên lấy hết đơn của một cửa hàng trong một lần và bị kill ở giới hạn bộ nhớ 512 MB, tại cửa hàng lớn nhất có 61.000 đơn
- Cái giá: bộ nhớ đỉnh tăng từ 210 MB lên 780 MB, và giới hạn giờ là 1 GB
- Chưa rõ: riêng cửa hàng lớn nhất chiếm 4 trong 38 phút, và chưa ai profile nó

### Traps
- Viết rằng máy database lớn hơn hoặc việc chạy song song nằm trong giải pháp cuối cùng
- Viết rằng CPU của database bị quá tải, hoặc từng query chậm
- Viết rằng code cuối cùng lấy hết đơn của một cửa hàng trong một lần
- Nêu lý do cửa hàng lớn nhất mất 4 phút
- Nêu số tiền tiết kiệm được
- Viết rằng dashboard đã dùng thư viện biểu đồ mới

## Version A

# Gộp query lấy món hàng, job báo cáo đêm giảm từ 5 giờ 40 phút còn 38 phút

Job báo cáo bán hàng ban đêm của chúng tôi từng chạy 5 giờ 40 phút, giờ còn 38 phút. Nó bắt đầu lúc 01:00 nên trước đây tới 06:40 mới xong, trong khi quản lý cửa hàng mở báo cáo lúc 06:00. Phần lớn thời gian chờ đến từ việc job gửi một query cho mỗi đơn hàng để lấy các món trong đơn.

Job tạo cho mỗi cửa hàng một báo cáo từ đơn hàng của 30 ngày gần nhất, và có 1.200 cửa hàng.

## Đổi sang máy database lớn hơn

Job này gần như toàn gọi database, nên nâng máy từ 8 lên 16 core có vẻ là việc hiển nhiên. Job vẫn chạy hết 5 giờ 25 phút.

Lúc đó tôi mới xem biểu đồ CPU. CPU chưa bao giờ vượt 20%, kể cả trước khi đổi máy. Chúng tôi quay lại máy 8 core.

## Chạy 8 cửa hàng cùng lúc

Các cửa hàng không phụ thuộc nhau, nên chúng tôi thử xử lý 8 cửa hàng song song. Thời gian chạy xuống còn 3 giờ 10 phút, đỡ hơn thật.

Nhưng API đơn hàng dùng chung database với job. Trong đêm đó, p95 của API tăng từ 120 ms lên 900 ms. Chúng tôi tắt chạy song song sau đúng một đêm.

## Đếm query của một cửa hàng

Sau đó tôi mới chịu đếm query của một cửa hàng:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

Cửa hàng này có 4298 đơn và job gửi 4301 query, vì mỗi đơn cần một query riêng để lấy món. Từng query thì nhanh. Thời gian chờ đến từ lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần.

## Gộp 1.000 đơn vào một query

Bản sửa đầu tiên lấy hết đơn của một cửa hàng trong một lần. Job bị kill ở cửa hàng lớn nhất, có 61.000 đơn, với giới hạn bộ nhớ 512 MB. Vì vậy, bản hiện tại chỉ lấy 1.000 đơn mỗi lần, và một query trả về các món của cả nhóm đó:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Vẫn cửa hàng 417 sau khi sửa:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Số query giảm từ 4301 xuống 8, nên job không còn phải chờ hàng nghìn lượt đi về. Tổng thời gian của cửa hàng này giảm từ 16.8s xuống 1.9s.

## Cái giá và những gì chưa rõ

Job giờ tốn bộ nhớ hơn trước. Mức đỉnh tăng từ 210 MB lên 780 MB, và chúng tôi đã nâng giới hạn lên 1 GB.

Riêng cửa hàng lớn nhất chiếm 4 trong 38 phút. Tôi chưa profile nên chưa giải thích được vì sao. Chúng tôi cũng chưa xem hóa đơn, nên không biết thay đổi này tiết kiệm được bao nhiêu tiền.

## Version B

# Job báo cáo đêm từ 5 giờ 40 phút xuống 38 phút: đếm query trước khi nâng máy

Job báo cáo bán hàng chạy ban đêm của chúng tôi trước đây mất 5 giờ 40 phút, giờ còn 38 phút. Nguyên nhân chính là job gọi database một lần cho mỗi đơn hàng.

Job này tạo một báo cáo cho mỗi cửa hàng, tổng cộng 1.200 cửa hàng, mỗi báo cáo lấy đơn hàng của 30 ngày gần nhất. Job bắt đầu lúc 01:00 và đến 06:40 mới xong, trong khi quản lý cửa hàng mở báo cáo lúc 06:00. Tức là họ bắt đầu xem 40 phút trước khi job chạy xong.

## Hai cách thử chưa giải quyết được vấn đề

**Nâng máy database từ 8 lên 16 core.** Job gần như chỉ toàn gọi database, nên cách này có vẻ hiển nhiên. Kết quả là job vẫn chạy 5 giờ 25 phút. Lúc đó chúng tôi mới xem biểu đồ CPU: mức sử dụng chưa bao giờ vượt 20%, kể cả trước khi đổi máy. Chúng tôi quay lại 8 core.

**Chạy 8 cửa hàng cùng lúc.** Các cửa hàng không phụ thuộc nhau nên có thể xử lý song song. Thời gian giảm còn 3 giờ 10 phút. Nhưng API đơn hàng dùng chung database đó, và p95 của API trong đêm ấy tăng từ 120 ms lên 900 ms. Chúng tôi tắt cách này sau một đêm.

## Đếm query của một cửa hàng

Sau đó chúng tôi mới chịu đếm số query khi xử lý một cửa hàng:

```
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

4.298 đơn hàng mà có tới 4.301 query: mỗi đơn một query để lấy các món trong đơn. Từng query chạy nhanh, nhưng mỗi lượt đi về qua mạng tốn khoảng 3 ms, lặp lại hàng nghìn lần. Riêng 4.298 lượt như vậy đã vào khoảng 13 giây trong tổng số 16,8 giây.

## Bản sửa: lấy món hàng theo lô 1.000 đơn

Thay vì hỏi database từng đơn một, code lấy các món hàng của 1.000 đơn trong một query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Cũng cửa hàng đó sau khi sửa:

```
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Số query giảm từ 4.301 xuống 8, thời gian xử lý cửa hàng này giảm từ 16,8 giây xuống 1,9 giây. Với toàn bộ job, thời gian chạy còn 38 phút, nghĩa là bắt đầu lúc 01:00 thì xong khoảng 01:38.

## Cái giá về bộ nhớ

Bản sửa đầu tiên lấy hết đơn hàng của một cửa hàng trong một lần. Job bị kill ở cửa hàng lớn nhất, có 61.000 đơn, vì giới hạn bộ nhớ là 512 MB. Đó là lý do bây giờ code chỉ lấy 1.000 đơn mỗi lần.

Dù đã chia lô, bộ nhớ vẫn cao hơn trước: mức đỉnh tăng từ 210 MB lên 780 MB. Chúng tôi đã nâng giới hạn lên 1 GB.

## Những gì còn bỏ ngỏ

- Riêng cửa hàng lớn nhất chiếm 4 trong 38 phút. Chúng tôi chưa profile nên chưa giải thích được.
- Chúng tôi chưa xem hóa đơn, nên chưa biết thay đổi này tiết kiệm được bao nhiêu tiền.

## Rút ra cho dịch vụ của bạn

Nếu một job dành phần lớn thời gian để gọi database, hãy đếm số query cho một đơn vị công việc (ở đây là một cửa hàng) và so thời gian trong database với tổng thời gian. Xem cả biểu đồ CPU trước khi nâng máy. Nếu định chạy song song, hãy kiểm tra xem còn dịch vụ nào dùng chung database. Và khi gộp query, hãy thử với khách hàng lớn nhất và theo dõi mức đỉnh bộ nhớ.

Winner 8: tie

---

# Item 9

## Reader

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

## Answer key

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

## Version A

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

## Version B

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

Winner 9: B

---

# Item 10

## Reader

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

## Answer key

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

## Version A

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

## Version B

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

Winner 10: A

---

# Item 11

## Reader

Backend developers who run small web services.

## Brief

report job notes. dumping everything here

result first I guess: the nightly sales report used to take 5 hours 40 minutes, now 38 minutes. it builds one report per store, 1,200 stores, last 30 days of orders each.

why we cared: it starts at 01:00, so it ended at 06:40, and store managers open the report at 06:00.

maybe start with "data is the new oil"? someone in sales suggested it.

attempt with a bigger database machine, 8 cores to 16. the slow job was almost all database calls so it seemed obvious. took 5 hours 25 minutes. then I looked at the CPU graph, it had never gone over 20%, even before. went back to 8.

what the final code does: loads the items for 1,000 orders in one query.

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

another attempt, 8 stores at the same time, because the stores don't depend on each other. 3 hours 10 minutes, better! but the order API uses the same database and its p95 went from 120 ms to 900 ms that night. turned it off after one night.

then I finally counted queries for one store:

store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s

one query per order to get its items. each query was fast. the waiting was the network round trip, about 3 ms each, thousands of times.

same store after:

store=417 orders=4298 queries=8 db_time=1.2s total=1.9s

first version of the fix loaded all orders of a store at once. the job was killed on the biggest store, 61,000 orders, the memory limit was 512 MB. that's why it's 1,000 at a time now.

memory is still higher than before: the peak was 210 MB, now 780 MB. we raised the limit to 1 GB.

btw we may switch the dashboard to another chart library, nothing decided.

did I say it ended at 06:40? yes, 40 minutes after managers start looking.

what I can't explain yet: the biggest store alone takes 4 of the 38 minutes. haven't profiled it. no idea either how much money this saves, didn't check the bill.

## Answer key

- A nightly job builds one sales report per store for 1,200 stores, from the last 30 days of orders
- It took 5 hours 40 minutes and now takes 38 minutes
- It starts at 01:00 and ended at 06:40; store managers open the report at 06:00
- Attempt: a database machine with 16 cores instead of 8, because the job was almost all database calls; 5 hours 25 minutes; the CPU had never gone over 20%; the team went back to 8
- Attempt: 8 stores at the same time, because the stores are independent; 3 hours 10 minutes; the p95 of the order API on the same database rose from 120 ms to 900 ms; turned off after one night
- Cause: one query per order to load its items; for store 417, 4298 orders took 4301 queries, 3.1s in the database and 16.8s in total; each round trip took about 3 ms
- Fix: load the items for 1,000 orders in one query; store 417 then took 8 queries, 1.2s in the database and 1.9s in total
- The first version of the fix loaded all orders of a store at once and was killed at the 512 MB memory limit on the biggest store, which has 61,000 orders
- Cost: peak memory rose from 210 MB to 780 MB, and the limit is now 1 GB
- Open: the biggest store alone takes 4 of the 38 minutes, and nobody has profiled it

### Traps
- Saying that the bigger database machine or the parallel run is part of the final solution
- Saying that the database CPU was overloaded, or that each query was slow
- Saying that the final code loads all orders of a store at once
- Giving a reason why the biggest store takes 4 minutes
- Stating how much money the change saves
- Saying that the dashboard uses a new chart library

## Version A

# From 5 hours 40 minutes to 38: fixing a nightly report that queried once per order

Our nightly sales report used to take 5 hours 40 minutes. It now takes 38 minutes.

The job builds one report per store, for 1,200 stores, each covering the last 30 days of orders. It starts at 01:00, so it used to finish at 06:40. Store managers open the report at 06:00.

The fix was to stop fetching order items one order at a time. We tried two other things first.

## Attempt 1: a bigger database machine

The slow job was almost all database calls, so a bigger database seemed the obvious answer. We went from 8 cores to 16, and the run took 5 hours 25 minutes.

Then we looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. The database wasn't short of CPU, so we went back to 8 cores.

## Attempt 2: 8 stores at a time

The stores don't depend on each other, so we processed 8 of them in parallel. The job dropped to 3 hours 10 minutes.

However, the order API uses the same database, and its p95 latency went from 120 ms to 900 ms that night. We turned parallelism off after one night.

## Counting the queries

Finally, we counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job was running one query per order to get that order's items. Each query was fast, but each also cost a network round trip of about 3 ms. Across 4,298 orders, that is roughly 13 seconds of waiting.

## The fix: 1,000 orders per query

The final code loads the items for 1,000 orders in one query, passing the order IDs as an array:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterward:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

Queries fell from 4,301 to 8, and the total time for this store fell from 16.8 seconds to 1.9.

## Why not load every order at once?

Our first version of the fix did that, loading all of a store's orders in one go. On the biggest store, with 61,000 orders, the job hit its 512 MB memory limit and was killed. That is why it now works in batches of 1,000.

Memory use is still higher than before. The peak rose from 210 MB to 780 MB, and we raised the limit to 1 GB. If you batch queries in a small service, check peak memory on your largest customer or store as well as run time.

## What we don't know yet

The biggest store alone takes 4 of the 38 minutes. We haven't profiled it, so we can't say why.

We also don't know how much money the change saves, because we haven't checked the bill.

## Takeaway

If a job spends most of its time on database calls, count the queries before changing the hardware or adding parallelism. In our case, each query was fast, and the problem was that there were thousands of them.

## Version B

# Batching item queries cut our nightly sales report from 5 hours 40 minutes to 38 minutes

Our nightly sales report starts at 01:00, and store managers open it at 06:00. It took 5 hours 40 minutes, so it ended at 06:40, 40 minutes after they started looking. The job builds one report for each of 1,200 stores from the last 30 days of orders. It was slow because it ran one query per order to fetch that order's items. It now loads the items for 1,000 orders in one query and finishes in 38 minutes.

## A bigger database barely helped

The slow job was almost all database calls, so a bigger database machine seemed the obvious fix. I went from 8 cores to 16, and the job took 5 hours 25 minutes.

Then I looked at the CPU graph. Usage had never gone over 20%, even before the upgrade. The database wasn't short of CPU, so I went back to 8 cores.

## Running stores in parallel hurt the order API

The stores don't depend on each other, so next I ran 8 of them at the same time. The job dropped to 3 hours 10 minutes, which was much better.

The order API uses the same database, though. That night its p95 latency went from 120 ms to 900 ms. I turned the parallel run off after one night.

## Counting the queries for one store

Finally I counted the queries for a single store:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

The job was making one query per order to get its items. Each query was fast, but each also waited on a network round trip of about 3 ms, thousands of times over. The database accounted for only 3.1s of the 16.8s.

The fix passes a batch of order IDs to a single query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Here is the same store afterwards:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

With far fewer round trips, the store went from 16.8s to 1.9s.

## Why the batches stop at 1,000 orders

My first version of the fix loaded all of a store's orders at once. On our biggest store, with 61,000 orders, the job hit the 512 MB memory limit and was killed. That's why it now works through 1,000 orders at a time.

Batching still costs memory. The job's peak was 210 MB before the change and is 780 MB now, so we raised the limit to 1 GB.

## What I can't explain yet

The biggest store alone takes 4 of the 38 minutes. I haven't profiled it, so I don't know why. I also don't know how much money the change saves, because I haven't checked the bill.

Winner 11: B

---

# Item 12

## Reader

Backend developers who run small web services.

## Brief

notes for the post about the double emails. not in order, sorry

we send appointment reminders by email for clinics. a scheduler puts one message per reminder in a queue, 4 workers read the queue and call the email provider.

for 6 days some reminders went out twice. 1,870 out of 41,200. we found out because a patient replied to one and asked why they got two. nothing on our side counted duplicates.

the fix that stayed: before calling the provider, the worker writes a row with a unique key on reminder_id. if the row is already there, it skips the send.

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

marketing wants this line somewhere: "our platform empowers 300 clinics to deliver a world-class patient experience".

first guess was the scheduler. we had started a second scheduler instance the week before, so I thought both were queueing the same reminders. took 50 reminders that went out twice and looked them up: one message each in the queue. so no. about 2 hours on that.

then I blamed the provider, because their status page showed slow sending that week, maybe they retried on their side. but their log had two separate requests from us with different request ids. we really did call them twice.

this is what finally showed it, same job in two workers:

09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s

the queue hides a message for 30 seconds after a worker takes it. if the worker hasn't deleted it by then, the queue gives it to another worker. a send normally takes 2 seconds. that week it went up to 48.

before the unique key we tried just raising the 30 seconds to 120. looked fine, but the next day we still had 12 duplicates. a deploy had restarted workers after the send and before the delete. we kept the 120 anyway.

unrelated: design is changing the colors of the email template next month.

after the unique key: 0 duplicates in 14 days.

not free though. if a worker dies after writing the row and before sending, that reminder never goes out. happened to 3 reminders in those 14 days. we now have a daily check that lists rows with no send_ok, and someone resends them by hand. the extra write adds about 4 ms per email.

again, the queue timeout was 30 seconds, that's the number that matters.

still open: does the provider accept an idempotency key? asked their support, no answer yet. also we haven't counted how many patients complained.

## Answer key

- The service emails appointment reminders for clinics; a scheduler puts one message per reminder in a queue, and 4 workers read it
- For 6 days, 1,870 of 41,200 reminders went out twice
- A patient's reply revealed it; nothing counted duplicates
- First suspicion: a second scheduler instance started the week before; 50 reminders that went out twice had one queue message each; about 2 hours were spent on it
- Second suspicion: retries at the email provider, whose status page showed slow sending; its log had two separate requests with different request ids
- The log shows job rem-58213 starting in worker 2 at 09:00:02 and in worker 4 at 09:00:32
- Cause: the queue hands a message to another worker when it is not deleted within 30 seconds; a send normally took 2 seconds but took up to 48 that week
- First fix: raise the timeout from 30 to 120 seconds; 12 duplicates still came the next day, because a deploy restarted workers after the send and before the delete; the 120 seconds stayed
- Second fix: write a row with a unique key on reminder_id before the send, and skip the send if the row exists; 0 duplicates in 14 days
- Cost: a worker that dies after the write and before the send loses the reminder; this happened to 3 reminders in 14 days; a daily check lists them and a person resends them; the write adds about 4 ms per email
- Open: whether the provider accepts an idempotency key; its support has not answered

### Traps
- Saying that monitoring or an alert detected the duplicates
- Saying that the second scheduler or the provider's own retries caused the duplicates
- Saying that the 120 second timeout alone stopped the duplicates
- Saying that no reminder is lost after the fix, or that lost reminders are resent automatically
- Saying that the provider accepts an idempotency key, or that the team uses one
- Stating how many patients complained
- Saying that the email template has changed

## Version A

# A 30-second queue timeout made us email some reminders twice

For 6 days, 1,870 of our 41,200 appointment reminders went out twice. Sends to our email provider had slowed down past the 30 seconds our queue waits before it hands a message to another worker. We learned about it when a patient replied to a reminder and asked why they got two. Nothing on our side counted duplicates.

We send these reminders for clinics. A scheduler puts one message per reminder in a queue, and 4 workers read the queue and call the email provider.

## The scheduler was my first suspect

We had started a second scheduler instance the week before, so I thought both instances were queueing the same reminders. I took 50 reminders that went out twice and looked them up. Each had only one message in the queue. That ruled out my theory, after about 2 hours.

Then I blamed the provider. Their status page showed slow sending that week, so maybe they had retried on their side. But their log had two separate requests from us, with different request ids. We had called them twice.

## Two workers, one job

These log lines showed what happened:

```text
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

When a worker takes a message, the queue hides it for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker. Worker 4 started the same job 30 seconds after worker 2, while worker 2 was still sending. Both sends succeeded.

A send normally takes 2 seconds. That week it went up to 48.

## A longer timeout wasn't enough

Our first change was to raise the timeout from 30 to 120 seconds. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so those messages were never removed from the queue. A longer timeout can't cover that gap. We kept the 120 seconds anyway.

## Writing a row before the send

The fix that stayed works like this. Before calling the provider, the worker writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A message can still reach a second worker, but that worker finds the row and doesn't call the provider. In the 14 days after this change, we had 0 duplicates.

## What it costs

The extra write adds about 4 ms per email.

The bigger cost is a lost reminder. If a worker dies after writing the row and before sending, the row blocks any later attempt, and that reminder never goes out. This happened to 3 reminders in those 14 days. We now have a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand.

## Still open

We don't know yet whether the provider accepts an idempotency key (an id sent with a request so the receiver can drop repeats). I asked their support and haven't had an answer. We also haven't counted how many patients complained.

## Version B

# Why some appointment reminders went out twice

We send appointment reminders by email for clinics. A scheduler puts one message per reminder in a queue, and 4 workers read the queue and call the email provider.

For 6 days, some reminders went out twice: 1,870 out of 41,200. Nothing on our side counted duplicates. We found out because a patient replied to one and asked why they got two.

The cause was our queue's visibility timeout of **30 seconds**. Sends had become slower than that.

## Two wrong guesses

My first guess was the scheduler. We had started a second scheduler instance the week before, so I thought both were queueing the same reminders. I took 50 reminders that had gone out twice and looked them up. Each had only one message in the queue. That ruled out double queueing, after about 2 hours.

Then I blamed the email provider. Their status page showed slow sending that week, so maybe they had retried on their side. But their log showed two separate requests from us, with different request IDs. We really had called them twice.

## The log that showed it

This is the same job in two workers:

```
09:00:02 worker=2 job=rem-58213 send_start
09:00:32 worker=4 job=rem-58213 send_start
09:00:41 worker=2 job=rem-58213 send_ok took=39s
09:00:43 worker=4 job=rem-58213 send_ok took=11s
```

When a worker takes a message, the queue hides it from the others for 30 seconds. If the worker hasn't deleted it by then, the queue gives it to another worker.

A send normally takes 2 seconds, well inside that window. That week, send times went up to 48 seconds. In the log above, worker 4 started the job 30 seconds after worker 2, while worker 2 was still sending. Both sends succeeded.

## Raising the timeout was not enough

We first raised the timeout from 30 seconds to 120. It looked fine, but the next day we still had 12 duplicates. A deploy had restarted workers after the send and before the delete, so those messages were still in the queue.

A longer timeout gives a slow send more room, but it does nothing for a worker that stops between sending and deleting. We kept the 120 seconds anyway.

## The fix that stayed: record the reminder before sending

Before calling the provider, the worker now writes a row with a unique key on `reminder_id`:

```sql
INSERT INTO sent_reminders (reminder_id) VALUES ($1) ON CONFLICT DO NOTHING;
```

If the row is already there, the worker skips the send. A second delivery of the same message therefore doesn't become a second email.

In the 14 days after adding the unique key, we had 0 duplicates.

## What it costs

The extra write adds about 4 ms per email.

The bigger cost is that a reminder can now be lost. If a worker dies after writing the row and before sending, the next worker sees the row and skips the send. This happened to 3 reminders in those 14 days.

We now run a daily check that lists rows with no `send_ok`, and someone resends those reminders by hand.

If you run a queue with a small service, compare its visibility timeout with how long your jobs take on a bad day, not only a normal one. And decide which failure you can handle: a job that runs twice, or one that needs to be found and rerun.

## Still open

- Does the email provider accept an idempotency key? We asked their support and have no answer yet.
- How many patients complained? We haven't counted.

---

*Our platform empowers 300 clinics to deliver a world-class patient experience.*

Winner 12: A
