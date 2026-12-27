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
