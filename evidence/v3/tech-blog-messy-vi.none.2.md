# Đầy ổ đĩa vì file tạm: sự cố 3 tiếng không tải được ảnh

Một ngày thứ Bảy, chức năng tải ảnh lên của chúng tôi ngừng hoạt động suốt 3 tiếng. Người phát hiện là một bạn chăm sóc khách hàng, vì chúng tôi không có cảnh báo ổ đĩa nào. Nguyên nhân là ổ đĩa 200 GB đã đầy cứng.

## Đi nhầm hướng: traffic tăng đột biến

Giả thuyết đầu tiên của chúng tôi là traffic tăng đột biến. Nhưng biểu đồ cho thấy traffic vẫn bình thường. Hướng này làm chúng tôi mất khoảng 40 phút.

## Nguyên nhân: file tạm chỉ được xóa khi thành công

Với mỗi lần tải lên, worker resize ghi một file tạm rồi mới tạo thumbnail. Vấn đề là worker chỉ xóa file tạm khi resize **thành công**. Gặp ảnh hỏng, bước resize báo lỗi và file tạm nằm lại mãi.

Lỗi này đã tồn tại suốt 5 tháng. Trong thời gian đó không có cảnh báo nào cho ổ đĩa.

## Cách sửa

Chúng tôi làm hai việc.

**1. Xóa file tạm trong khối `finally`.** File tạm giờ được xóa dù resize thành công hay thất bại. Đoạn mã Python dưới đây chỉ để minh họa ý tưởng, không phải mã thật của worker (các hàm trong đó là tên giả định):

```python
tmp_path = None
try:
    tmp_path = write_temp_file(upload)
    create_thumbnail(tmp_path)
finally:
    if tmp_path and os.path.exists(tmp_path):
        os.remove(tmp_path)
```

**2. Thêm cảnh báo ổ đĩa.** Hệ thống giờ báo khi ổ đầy 80%.

## Điều chúng tôi chưa biết

Chúng tôi chưa đếm số người dùng bị ảnh hưởng, nên chưa thể đưa ra con số.

## Bạn có thể kiểm tra gì trên dịch vụ của mình

- Chỗ nào ghi file tạm, và file đó có được xóa khi xử lý lỗi không?
- Khi đầu vào hỏng, chẳng hạn một file ảnh lỗi, thì những gì còn nằm lại trên ổ đĩa?
- Ổ đĩa đã có cảnh báo chưa, hay bạn sẽ biết tin từ bộ phận chăm sóc khách hàng như chúng tôi?
