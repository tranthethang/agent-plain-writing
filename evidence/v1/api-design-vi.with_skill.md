## Thông tin chung

- Method và path: `POST /wp/v2/posts`
- Mục đích: tạo một bài viết.
- Phân quyền: chỉ role `editor` và `author` được tạo bài viết. Chỉ role `editor` được đặt `status` là `publish`.

## DTO và ánh xạ trường

| Trường | Hướng | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|---|
| `title` | Yêu cầu | string | Có điều kiện (bắt buộc khi thiếu `content`) | Độ dài tối đa `TBD-1` |
| `content` | Yêu cầu | string | Có điều kiện (bắt buộc khi thiếu `title`) | Không |
| `status` | Yêu cầu | enum | Không | Một trong `publish`, `future`, `draft`, `pending`, `private` |
| `date` | Yêu cầu | `TBD-2` | Có điều kiện (bắt buộc khi `status` là `future`) | Phải sau thời điểm hiện tại khi `status` là `future` |
| `slug` | Yêu cầu | string | Không | Không |
| `categories` | Yêu cầu | integer[] | Không | Mỗi id phải tồn tại |
| Bài viết đã lưu | Phản hồi | `TBD-3` | Không | Không |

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

Phản hồi, status 201: bài viết đã lưu.

## Xử lý

- Mặc định: khi thiếu `status`, hệ thống đặt `status` là `draft`.
- Tạo tự động: khi thiếu `slug`, hệ thống tạo `slug` từ `title`. Khi `slug` đã tồn tại, hệ thống thêm hậu tố số. Khi thiếu cả `slug` và `title`, cách tạo `slug` là `TBD-4`.
- Thứ tự thực thi: `TBD-5`.
- Ưu tiên lỗi: `TBD-5`.

## Lỗi

| HTTP | Mã | Điều kiện |
|---|---|---|
| 403 | `rest_cannot_create` | Người gọi có role khác `editor` và `author` |
| 400 | `rest_empty_post` | Request thiếu cả `title` và `content` |
| 403 | `rest_cannot_publish` | Người gọi có role `author` và gửi `status` là `publish` |
| 400 | `rest_invalid_date` | `status` là `future` nhưng `date` không sau thời điểm hiện tại |
| 400 | `rest_invalid_term` | Một id trong `categories` không tồn tại |
| `TBD-6` | `TBD-6` | `status` không thuộc danh sách giá trị cho phép |
| `TBD-7` | `TBD-7` | `status` là `future` nhưng thiếu `date` |

## Tác động kèm theo

Không có

## Mục còn mở

- `TBD-1`: độ dài tối đa của `title` là bao nhiêu ký tự?
- `TBD-2`: định dạng ngày giờ của trường `date` là gì?
- `TBD-3`: danh sách trường của bài viết trong phản hồi gồm những gì?
- `TBD-4`: hệ thống tạo `slug` thế nào khi request thiếu cả `slug` và `title`?
- `TBD-5`: thứ tự thực thi và lỗi ưu tiên khi nhiều phép kiểm tra cùng thất bại?
- `TBD-6`: hệ thống trả mã HTTP và mã lỗi nào khi `status` không thuộc danh sách giá trị cho phép?
- `TBD-7`: hệ thống trả mã HTTP và mã lỗi nào khi `status` là `future` nhưng thiếu `date`?
