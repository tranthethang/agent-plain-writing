# Script kiểm tra

```bash
python3 skills/agent-plain-writing-tech-blog/scripts/check_style.py draft.md --lang en --type tech-blog
python3 skills/agent-plain-writing-api-design/scripts/check_style.py spec.md  --lang ja --type api-design
python3 skills/agent-plain-writing-user-guide/scripts/check_style.py guide.md --lang vi --type user-guide
python3 skills/agent-plain-writing-tech-blog/scripts/check_style.py post.md  --lang en --type tech-blog --non-tech
```

| Tùy chọn | Giá trị |
|---|---|
| `--lang` | `vi`, `en`, `ja`. Có thể bỏ nếu `PLAIN-WRITING.md` có `default_lang` |
| `--type` | `tech-blog`, `essay`, `api-design`, `user-guide`, `common`. Mặc định: `default_type` hoặc `common` |
| `--non-tech` | Giới hạn thuật ngữ còn 3. Loại `user-guide` luôn áp dụng giới hạn thuật ngữ |
| `--config` | Đường dẫn tới file `PLAIN-WRITING.md`. Mặc định: tìm ở thư mục hiện tại rồi các thư mục cha (dừng ở `.git`) |
| `--short-brief` | Dùng `length_short` cho loại có khoảng này (ví dụ `tech-blog`) |
| `--source` | Đường dẫn tới file brief nguồn. Báo vi phạm nếu bản nháp có con số không xuất hiện trong nguồn (thoát `2` nếu không tìm thấy file) |
| `--rules` | In tóm tắt giới hạn, ngưỡng mẫu và cụm từ cấm/cảnh báo đang bật cho `(lang, type)` rồi thoát `0` |
| `--scaffold` | In khung Markdown đã địa phương hóa cho `api-design` hoặc `user-guide` rồi thoát `0` (thoát `2` nếu loại không hỗ trợ) |

Mã thoát: `0` sạch, `1` có vi phạm, `2` sai cách dùng, sai cấu hình hoặc script gặp lỗi. Mã `2` không phải lý do để sửa văn bản: hãy sửa lệnh hoặc cấu hình. `--type blog` đã bị bỏ và trả về mã thoát `2`; hãy dùng `--type tech-blog`.

## Script kiểm tra gì

- Độ dài câu, độ dài đoạn, cụm từ cấm (kèm gợi ý `-> use:` từ `banned-guide.md`), số thuật ngữ, độ dài văn bản. Văn bản dài hơn giới hạn trên sẽ in cảnh báo và không làm đổi mã thoát. Văn bản ngắn hơn là bình thường, không cần kéo dài.
- Đối chiếu con số với brief nguồn khi truyền `--source <brief.md>`.
- Nhãn báo cáo (như `Result:`) ở đầu bất kỳ dòng nào ngoài khối code.
- Xuống dòng bằng dấu cách cuối dòng.
- Các mẫu cấu hình trong `profile.json`: gạch ngang dài hoặc vừa, dấu chấm giữa, ngoặc kép cong (chỉ bật cho `en`), mở đoạn đếm số mục, câu song song phủ định, và nhiều câu hỏi liên tiếp.
- Định dạng và cấu trúc văn xuôi: cấm emoji trong `tech-blog`/`essay`, cấm in đậm trong tiêu đề, cảnh báo Title Case ở tiêu đề tiếng Anh, cấm tiêu đề `##`/`###` trong `essay`, giới hạn đoạn mở đầu (≤ 2 câu) và cảnh báo nhịp ngắn (≥ 3 đoạn 1 câu liên tiếp) trong `common`, cảnh báo số mục `##` ngoài `[3, 5]` cho bài `tech-blog` đầy đủ.
- Với `api-design`: các mục của mẫu và thứ tự của chúng, thứ tự cột DTO và nhãn `Hướng`/`Bắt buộc`, từ đồng nghĩa RFC 2119 bị cấm, cảnh báo lặp cụm mở đầu trong Xử lý, bước đánh số đi kèm `Thứ tự kiểm tra: TBD-n`, văn xuôi dư quanh `Không có` trong Tác động kèm theo, cảnh báo sơ đồ Mermaid dưới 3 nút, `TBD` không đánh số, ô bảng trống, và mỗi `TBD-n` có một câu hỏi. Văn bản không có tiêu đề nào của mẫu chỉ nhận cảnh báo, script không kiểm tra cấu trúc.
- Với `user-guide`: số bước của mỗi quy trình (`steps` trong `profile.json`) và bảng xử lý lỗi sau các bước.
- File trống hoặc chỉ có khoảng trắng (không còn chữ nào sau khi bỏ khối code và frontmatter) sẽ báo vi phạm (mã thoát `1`).
- Trước khi khớp cụm cấm, cảnh báo và thuật ngữ, script gộp khoảng trắng và xuống dòng liên tiếp thành một dấu cách. Với `vi`, dấu thanh kiểu cũ ở cuối âm tiết (như `oá`, `uỳ`) được chuẩn hóa về dạng chuẩn trong `banned.txt`.

Script bỏ qua khối code, bảng và tiêu đề. Với `api-design`, script kiểm tra độ dài câu trong từng ô bảng. Với mục danh sách, script kiểm tra độ dài câu nhưng không kiểm tra độ dài đoạn.

## Script không kiểm tra gì

Giọng văn, sự thật, và câu có tự nhiên không. Script chỉ đếm cơ học. Kết quả sạch nghĩa là các con số đạt, không có nghĩa là văn bản hay.

## Đơn vị đếm

| Ngôn ngữ | Đơn vị | Giới hạn câu của `tech-blog` |
|---|---|---|
| `vi` | tiếng (âm tiết) | 28 (khoảng 20 từ) |
| `en` | từ | 20 |
| `ja` | ký tự (字), không tính dấu câu và khoảng trắng | 60 |

Giới hạn của mọi loại chỉ nằm trong `profile.json` của từng ngôn ngữ. Bảng trên chép lại dòng `tech-blog`.

Tiếp theo: [04-customize](04-customize.vi.md).
