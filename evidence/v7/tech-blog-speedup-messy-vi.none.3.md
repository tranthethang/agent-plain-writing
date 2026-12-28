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
