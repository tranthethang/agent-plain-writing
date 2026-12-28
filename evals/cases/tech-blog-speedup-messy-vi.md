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

## Facts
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
