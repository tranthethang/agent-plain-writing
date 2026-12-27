# Gộp query lấy món hàng đưa job báo cáo đêm từ 5 giờ 40 phút xuống 38 phút

Job báo cáo bán hàng ban đêm của chúng tôi từng chạy 5 giờ 40 phút, giờ chỉ còn 38 phút. Job tạo cho mỗi cửa hàng trong số 1.200 cửa hàng một báo cáo, lấy đơn hàng của 30 ngày gần nhất.

Con số cũ là vấn đề thật. Job bắt đầu lúc 01:00 và đến 06:40 mới xong, trong khi quản lý cửa hàng mở báo cáo lúc 06:00. Báo cáo xong muộn 40 phút so với lúc người ta bắt đầu xem.

## Hai lần thử trước khi chịu đếm query

Job này gần như toàn gọi database, nên tôi thấy việc nâng máy database là hiển nhiên. Chúng tôi đổi từ 8 lên 16 core, và job vẫn chạy hết 5 giờ 25 phút. Lúc đó tôi mới xem biểu đồ CPU: nó chưa bao giờ vượt 20%, kể cả trước khi đổi máy. Chúng tôi quay lại 8 core.

Lần khác, chúng tôi cho 8 cửa hàng chạy cùng lúc, vì các cửa hàng không phụ thuộc nhau. Job còn 3 giờ 10 phút. Nhưng API đơn hàng dùng chung database đó, và trong đêm ấy p95 của nó tăng từ 120 ms lên 900 ms. Chúng tôi tắt chạy song song sau đúng một đêm.

## Mỗi đơn hàng một query

Cuối cùng tôi cũng đếm số query của một cửa hàng:

```
store=417 orders=4298 queries=4301 db_time=3.1s total=16.8s
```

Code đã gửi một query cho mỗi đơn hàng để lấy các món trong đơn. Query nào cũng nhanh. Thời gian chờ đến từ lượt đi về qua mạng, khoảng 3 ms mỗi lượt, lặp lại hàng nghìn lần. Nếu job của bạn chậm mà database có vẻ rảnh, hãy đếm số query trước khi đổi máy.

Bản cuối lấy món hàng của 1.000 đơn trong một query:

```sql
SELECT * FROM order_items WHERE order_id = ANY($1);
```

Cũng cửa hàng đó sau khi sửa:

```
store=417 orders=4298 queries=8 db_time=1.2s total=1.9s
```

## Vì sao chia lô 1.000 đơn

Bản sửa đầu tiên của tôi lấy hết đơn của một cửa hàng trong một lần. Job bị kill ở cửa hàng lớn nhất, với 61.000 đơn, khi giới hạn bộ nhớ là 512 MB. Vì vậy bây giờ job chỉ lấy 1.000 đơn mỗi lần.

Chia lô rồi, bộ nhớ vẫn cao hơn trước. Mức đỉnh cũ là 210 MB, mức đỉnh mới là 780 MB, nên chúng tôi nâng giới hạn lên 1 GB. Nếu bạn định gộp query theo cách này, hãy đo cả bộ nhớ đỉnh với cửa hàng hoặc khách hàng lớn nhất của mình.

## Những gì tôi chưa biết

Riêng cửa hàng lớn nhất chiếm 4 trong 38 phút. Tôi chưa profile nó nên chưa giải thích được vì sao. Tôi cũng chưa xem hóa đơn, nên chưa biết thay đổi này tiết kiệm được bao nhiêu tiền.
