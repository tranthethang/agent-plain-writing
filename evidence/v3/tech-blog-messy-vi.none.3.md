# Ổ đĩa đầy vì file tạm: 3 tiếng không tải được ảnh

Một ngày thứ Bảy, chức năng tải ảnh lên của chúng tôi ngừng hoạt động suốt 3 tiếng. Nguyên nhân là ổ đĩa 200 GB đã đầy cứng. Người phát hiện sự cố là một bạn chăm sóc khách hàng, vì chúng tôi không có cảnh báo nào cho ổ đĩa.

Chúng tôi chưa đếm nên chưa biết có bao nhiêu người dùng bị ảnh hưởng.

## Hướng điều tra sai: traffic tăng đột biến

Ban đầu, chúng tôi nghĩ traffic tăng đột biến là thủ phạm. Nhưng biểu đồ cho thấy traffic hoàn toàn bình thường. Hướng này làm chúng tôi mất khoảng 40 phút.

## Nguyên nhân thật: file tạm chỉ được xóa khi thành công

Với mỗi lần tải ảnh lên, worker resize ghi một file tạm rồi mới tạo thumbnail. Vấn đề là worker chỉ xóa file tạm khi resize **thành công**. Gặp ảnh hỏng, bước resize báo lỗi và file tạm nằm lại mãi.

Lỗi này đã tồn tại suốt 5 tháng.

Đoạn mã giả dưới đây minh họa logic đó:

```python
tmp = write_temp_file(upload)
create_thumbnail(tmp)   # ảnh hỏng: ném lỗi tại đây
delete(tmp)             # không bao giờ chạy tới
```

## Cách sửa

Chúng tôi chuyển việc xóa file tạm vào khối `finally`, để file được dọn dù resize thành công hay thất bại:

```python
tmp = write_temp_file(upload)
try:
    create_thumbnail(tmp)
finally:
    delete(tmp)
```

## Phần quan trọng: không có cảnh báo

Sửa đoạn code trên giải quyết được nguồn rác này. Nhưng chuyện đáng nói không kém là ổ đĩa đầy mà hệ thống không hề báo cho chúng tôi. Giờ chúng tôi đã có cảnh báo khi ổ đĩa đầy 80%.

## Bạn có thể kiểm tra gì ở dịch vụ của mình

- **Cảnh báo ổ đĩa:** đã có chưa, và ai nhận được nó?
- **File tạm:** khi bước xử lý ở giữa ném lỗi, lệnh xóa có còn được chạy không?
- **Đầu vào hỏng:** thử đưa một file ảnh hỏng qua luồng tải lên, rồi xem trên đĩa còn sót lại gì.
