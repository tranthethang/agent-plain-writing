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
