# Gom query món hàng, job báo cáo đêm từ 5 giờ 40 phút còn 38 phút

Job báo cáo bán hàng ban đêm của chúng tôi từng chạy 5 giờ 40 phút, giờ còn 38 phút. Nó tạo cho mỗi cửa hàng trong số 1.200 cửa hàng một báo cáo, lấy đơn hàng của 30 ngày gần nhất.

Con số cũ là vấn đề thật. Job bắt đầu lúc 01:00 và tới 06:40 mới xong, trong khi quản lý cửa hàng mở báo cáo lúc 06:00. Báo cáo đến muộn 40 phút so với lúc họ bắt đầu xem.

## Hai lần thử trước khi chịu đếm query

Job này gần như chỉ toàn gọi database, nên tôi thấy việc đổi sang máy database lớn hơn là hiển nhiên. Chúng tôi nâng từ 8 lên 16 core, và job vẫn chạy 5 giờ 25 phút. Lúc đó tôi mới mở biểu đồ CPU: nó chưa bao giờ vượt 20%, kể cả trước khi đổi máy. Chúng tôi quay lại 8 core.

Lần khác, chúng tôi cho chạy 8 cửa hàng cùng lúc, vì các cửa hàng không phụ thuộc nhau. Job còn 3 giờ 10 phút. Nhưng API đơn hàng dùng chung database đó, và p95 của nó tăng từ 120 ms lên 900 ms trong đêm ấy. Chúng tôi tắt chế độ này sau đúng một đêm.

## Mỗi đơn hàng một query

Sau đó tôi mới đếm query của một cửa hàng:

```text
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

Code gửi một query cho mỗi đơn hàng để lấy các món trong đơn. Query nào cũng nhanh. Thời gian chờ đến từ lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần.

Bản sửa cuối dùng một query để lấy món hàng của 1.000 đơn:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Vẫn cửa hàng đó sau khi sửa:

```text
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

## Gom quá tay thì hết bộ nhớ

Bản sửa đầu tiên của chúng tôi lấy hết đơn của một cửa hàng trong một lần. Ở cửa hàng lớn nhất, với 61.000 đơn, job bị kill vì giới hạn bộ nhớ là 512 MB. Vì vậy giờ job chỉ lấy 1.000 đơn mỗi lần.

Bộ nhớ vẫn cao hơn code cũ. Mức đỉnh trước đây là 210 MB, giờ là 780 MB, nên chúng tôi đã nâng giới hạn lên 1 GB.

## Phần tôi chưa giải thích được

Riêng cửa hàng lớn nhất chiếm 4 trong 38 phút, và tôi chưa profile để biết vì sao. Tôi cũng chưa biết thay đổi này tiết kiệm được bao nhiêu tiền, vì chưa xem hóa đơn.
