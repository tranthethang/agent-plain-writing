# Gộp query lấy món hàng, job báo cáo đêm từ 5 giờ 40 phút còn 38 phút

Job báo cáo bán hàng ban đêm của nhóm mình trước đây chạy 5 giờ 40 phút, giờ còn 38 phút. Nó tạo cho mỗi cửa hàng một báo cáo từ đơn hàng của 30 ngày gần nhất, tổng cộng 1.200 cửa hàng.

Con số cũ là vấn đề vì job bắt đầu lúc 01:00 và tới 06:40 mới xong. Quản lý cửa hàng thì mở báo cáo lúc 06:00, sớm hơn 40 phút.

## Hai lần thử trước khi đếm query

Job này gần như toàn gọi database, nên mình thấy việc nâng máy database từ 8 lên 16 core là hiển nhiên. Job chạy hết 5 giờ 25 phút. Lúc đó mình mới xem biểu đồ CPU: nó chưa bao giờ vượt 20%, kể cả trước khi đổi máy. Nhóm quay lại 8 core.

Lần tiếp theo, mình cho chạy 8 cửa hàng cùng lúc, vì các cửa hàng không phụ thuộc nhau. Job còn 3 giờ 10 phút. Nhưng API đơn hàng dùng chung database đó, và p95 của nó tăng từ 120 ms lên 900 ms trong đêm. Mình tắt sau đúng một đêm.

## Đếm query của một cửa hàng

Sau đó mình mới chịu đếm query. Đây là số của cửa hàng 417:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

Code gửi một query cho mỗi đơn hàng để lấy các món trong đơn. Từng query chạy nhanh, nhưng mỗi lượt đi về qua mạng mất khoảng 3 ms. Job lặp lại lượt đó hàng nghìn lần và phần lớn thời gian là ngồi chờ.

Bản sửa cuối dùng một query để lấy món hàng của 1.000 đơn:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Cũng cửa hàng đó sau khi sửa:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

## Vì sao mỗi lần chỉ lấy 1.000 đơn

Bản sửa đầu tiên của mình lấy hết đơn của một cửa hàng trong một lần. Job bị kill ở cửa hàng lớn nhất, có 61.000 đơn, khi giới hạn bộ nhớ là 512 MB. Vì vậy giờ job chỉ lấy 1.000 đơn mỗi lần.

Chia lô rồi, job vẫn tốn bộ nhớ hơn trước. Mức đỉnh trước đây là 210 MB, giờ là 780 MB, nên nhóm mình nâng giới hạn lên 1 GB.

## Phần mình chưa giải thích được

Riêng cửa hàng lớn nhất chiếm 4 trong 38 phút, và mình chưa profile để biết vì sao. Mình cũng chưa xem hóa đơn, nên chưa biết thay đổi này tiết kiệm được bao nhiêu tiền.
