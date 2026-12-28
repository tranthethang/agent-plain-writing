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
