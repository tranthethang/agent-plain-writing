# Tài liệu thiết kế API: Tạo bài viết

## 1. Thông tin chung
- **Endpoint:** `POST /wp/v2/posts`
- **Mục đích:** Tạo một bài viết.
- **Đối tượng sử dụng:** Lập trình viên backend và QA phục vụ triển khai và kiểm thử.

---

## 2. Thuật ngữ và Trường dữ liệu
- `title`: Tiêu đề bài viết. Độ dài tối đa: `TBD`.
- `content`: Nội dung bài viết.
- `status`: Trạng thái xuất bản của bài viết. Giá trị cho phép: `publish`, `future`, `draft`, `pending`, `private`. Mặc định: `draft`.
- `slug`: Phần URL duy nhất của bài viết.
- `date`: Ngày của bài viết (áp dụng kiểm tra khi `status` là `future`).
- `categories`: Danh sách id danh mục (số nguyên).

---

## 3. Phân quyền (Permissions)
- Chỉ người dùng có role `editor` và `author` mới được phép tạo bài viết. Bất kỳ role nào khác sẽ bị từ chối với mã lỗi HTTP 403 (`rest_cannot_create`).
- Riêng trạng thái `status` là `publish`: Chỉ role `editor` được phép thiết lập. Nếu role `author` gửi `status` là `publish`, hệ thống trả về mã lỗi HTTP 403 (`rest_cannot_publish`).

---

## 4. Quy tắc nghiệp vụ (Business Rules)
- **Nội dung bắt buộc:** Yêu cầu phải có `title` hoặc `content`. Nếu thiếu cả hai trường này, hệ thống trả về mã lỗi HTTP 400 (`rest_empty_post`).
- **Xử lý `slug`:**
  - Nếu thiếu `slug`, hệ thống tự động tạo từ `title`.
  - Nếu slug đã tồn tại, hệ thống tự động thêm hậu tố số.
- **Quy tắc ngày tháng (`date`):**
  - Khi `status` là `future`, giá trị của `date` bắt buộc phải sau thời điểm hiện tại. Nếu không thỏa mãn, hệ thống trả về mã lỗi HTTP 400 (`rest_invalid_date`).
- **Danh mục (`categories`):**
  - Mỗi id trong mảng `categories` phải tồn tại trong hệ thống.
  - Nếu có id không tồn tại, hệ thống trả về mã lỗi HTTP 400 (`rest_invalid_term`).

---

## 5. Phản hồi API (Responses)

### 5.1. Thành công
- **HTTP 201 Created:** Tạo bài viết thành công, trả về dữ liệu bài viết đã lưu.

### 5.2. Lỗi
- **HTTP 400 Bad Request:**
  - `rest_empty_post`: Thiếu cả `title` và `content`.
  - `rest_invalid_date`: `status` là `future` nhưng `date` không sau thời điểm hiện tại.
  - `rest_invalid_term`: Có id trong `categories` không tồn tại.
- **HTTP 403 Forbidden:**
  - `rest_cannot_create`: Người dùng không thuộc role `editor` hoặc `author`.
  - `rest_cannot_publish`: Người dùng có role `author` cố gắng đặt `status` là `publish`.
