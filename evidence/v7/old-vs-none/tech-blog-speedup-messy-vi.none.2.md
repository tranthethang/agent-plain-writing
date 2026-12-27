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
