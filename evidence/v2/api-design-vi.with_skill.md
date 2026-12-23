## Thông tin chung

- Method và path: `POST /wp/v2/posts`
- Mục đích: tạo một bài viết.
- Phân quyền: chỉ role `editor` và `author` được tạo bài viết. Chỉ role `editor` được đặt `status` là `publish`.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|---|
| `title` | Yêu cầu | string | Có điều kiện (`title` hoặc `content`) | Độ dài tối đa: `TBD-1` |
| `content` | Yêu cầu | string | Có điều kiện (`title` hoặc `content`) | Không |
| `status` | Yêu cầu | enum | Không | `publish`, `future`, `draft`, `pending`, `private` |
| `date` | Yêu cầu | `TBD-2` | Có điều kiện (khi `status` là `future`) | Phải sau thời điểm hiện tại khi `status` là `future` |
| `slug` | Yêu cầu | string | Không | Không |
| `categories` | Yêu cầu | array (integer) | Không | Mỗi id phải tồn tại |
| bài viết đã lưu | Phản hồi | `TBD-3` | Không áp dụng | Không |

## Endpoint

Yêu cầu:

```json
{
  "title": "Bài viết mẫu",
  "content": "Nội dung bài viết mẫu.",
  "status": "draft",
  "slug": "bai-viet-mau",
  "categories": [1, 2]
}
```

Phản hồi, status 201: bài viết đã lưu (`TBD-3`).

## Xử lý

- Mặc định: khi thiếu `status`, hệ thống đặt `status` là `draft`.
- Sinh giá trị: khi thiếu `slug`, hệ thống tạo `slug` từ `title`. Trường hợp thiếu cả `title` và `slug`: `TBD-4`.
- Xử lý trùng: khi `slug` đã tồn tại, hệ thống thêm hậu tố số (`TBD-7`).
- Lưu trữ: hệ thống lưu bài viết với dữ liệu đã gửi và giá trị đã sinh.
- Thứ tự thực thi và ưu tiên lỗi: `TBD-5`.

## Lỗi

| HTTP | Mã | Điều kiện |
|---|---|---|
| 403 | `rest_cannot_create` | Người gọi có role khác `editor` và `author` |
| 400 | `rest_empty_post` | Thiếu cả `title` và `content` |
| 403 | `rest_cannot_publish` | Người gọi có role `author` và gửi `status` là `publish` |
| 400 | `rest_invalid_date` | `status` là `future` và `date` không sau thời điểm hiện tại |
| 400 | `rest_invalid_term` | Một hoặc nhiều id trong `categories` không tồn tại |
| `TBD-6` | `TBD-6` | `status` không thuộc `publish`, `future`, `draft`, `pending`, `private` |

## Tác dụng phụ

Không có

## Vấn đề còn mở

- `TBD-1`: Độ dài tối đa của `title` là bao nhiêu ký tự?
- `TBD-2`: Kiểu dữ liệu, định dạng và múi giờ của trường `date` là gì?
- `TBD-3`: Schema phản hồi HTTP 201 của bài viết đã lưu gồm những trường nào?
- `TBD-4`: Khi thiếu cả `title` và `slug` (chỉ có `content`), hệ thống tạo `slug` từ đâu?
- `TBD-5`: Thứ tự kiểm tra và lỗi ưu tiên khi nhiều điều kiện lỗi xảy ra cùng lúc là gì?
- `TBD-6`: Khi `status` nhận giá trị ngoài danh sách cho phép, hệ thống trả mã HTTP và mã lỗi nào?
- `TBD-7`: Khi `slug` đã tồn tại, định dạng hậu tố số là gì?
