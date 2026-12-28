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
