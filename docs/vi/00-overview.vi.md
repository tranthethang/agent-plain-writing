# Tổng quan

`agent-plain-writing` là bộ năm skill cho AI agent, mỗi loại văn bản một sub-skill (`agent-plain-writing-common` đồng thời đóng vai trò fallback cho yêu cầu chưa rõ loại). Các skill yêu cầu AI viết văn bản ngắn, cụ thể bằng tiếng Việt (`vi`), tiếng Anh (`en`) hoặc tiếng Nhật (`ja`).

## Vấn đề

Bản nháp của AI thường có cùng một số lỗi:

- Câu dài, khó theo dõi.
- Thuật ngữ mà người đọc không biết.
- Khi viết cho người ngoài ngành, AI giải thích mọi chi tiết kỹ thuật. Văn bản dài hơn nhưng không rõ hơn.

Thêm chữ "rõ ràng" hay "thân thiện" vào prompt không sửa được. Skill dùng giới hạn đếm được, ví dụ có thể bắt chước, và một lượt sửa riêng.

| | |
|---|---|
| Xấu | Hệ thống sử dụng cơ chế bộ nhớ đệm nhằm tối ưu hóa hiệu năng truy xuất dữ liệu. |
| Tốt | Hệ thống lưu lại kết quả đã tính. Lần sau, hệ thống trả lời nhanh hơn. |

## Gồm những gì

- **Năm sub-skill**, `agent-plain-writing-<type>`. Mỗi sub-skill có quy tắc lõi và quy trình (6 quy tắc chung và quy tắc riêng cho từng nhóm giọng văn, viết nháp, kiểm tra rồi sửa), cùng giọng văn, cấu trúc và độ dài của loại đó. `agent-plain-writing-common` xử lý thông báo, viết lại câu trả lời và yêu cầu chưa rõ loại (kèm bảng chuyển giao sang bốn loại còn lại).
- **Năm loại văn bản trong hai nhóm giọng văn:** `plain` (`tech-blog`, `api-design`, `user-guide`, `common`) và `creative` (`essay`). Mỗi loại có một file trong `shared/doc-types/`.
- **Ba thư mục ngôn ngữ** chứa đơn vị đếm, giới hạn số, cụm từ cấm, danh sách thuật ngữ và ví dụ.
- **Một script kiểm tra**, `check_style.py` (Python 3.15+, chỉ dùng thư viện chuẩn). Mỗi sub-skill giữ một bản sao riêng.
- **Một script tùy chọn**, `writing_run.py`. Script này lưu từng bước và ghi log, chỉ khi bạn yêu cầu tạo run hoặc ghi log.
- **Bộ eval** trong `evals/` (xem [05-evals](05-evals.vi.md)).

`prose`, `poetry` và `screen-design` hiện nằm ngoài phạm vi.

## Ai sở hữu quy tắc nào

Mỗi thông tin có một file chủ trong `shared/`. File khác chỉ trỏ tới file đó. File `SKILL.md` của mỗi sub-skill được sinh ra từ `shared/` và không bao giờ sửa tay.

| Thông tin | File chủ |
|---|---|
| Quy trình và quy tắc lõi | `shared/skill-core.md` |
| Họ giọng văn | `shared/families/<family>.md` |
| Giọng văn, cấu trúc, độ dài, nhịp câu | `shared/doc-types/<type>.md` |
| Đơn vị đếm và giới hạn số | `shared/languages/<lang>/profile.json` |
| Cụm từ cấm | `shared/languages/<lang>/banned.txt` (danh sách cho checker), `banned-guide.md` (AI đọc file này) |
| Bẫy ngữ pháp, đại từ, từ chỉ mức độ | `shared/languages/<lang>/profile.md` |
| Danh sách thuật ngữ | `shared/languages/<lang>/terms.txt` |
| Chuyển giao fallback giữa các sub-skill | `shared/doc-types/common.md` |

Về giới hạn và cấu trúc, `doc-types` thắng `skill-core.md`. Về từ ngữ và ngữ pháp, `languages` thắng `doc-types`. Về mức được thêm ngoài nguồn, họ văn và `doc-types` thắng core rules; các dữ kiện thuộc quy tắc "No invention" (không bịa) thì không bao giờ đổi. Bảng đầy đủ nằm trong `AGENTS.md`.

## Cấu trúc repo

```
.
├── README.md
├── AGENTS.md                 # quy tắc khi sửa repo này
├── docs/{en,vi,ja}/          # tài liệu này
├── evals/                    # ca thử, prompt smoke, bộ chấm, prompt giám khảo
├── scripts/sync_shared.py    # sinh skills/ từ shared/
├── shared/                   # nơi duy nhất để sửa nội dung skill
│   ├── skill-core.md
│   ├── families/             # plain.md, creative.md
│   ├── doc-types/            # tech-blog, essay, api-design, user-guide, common
│   ├── languages/{vi,en,ja}/ # profile.json, profile.md, banned.txt, banned-guide.md,
│   │                         # terms.txt, examples/
│   ├── templates/PLAIN-WRITING.example.md
│   ├── references/           # staged-run.md, extend.md
│   └── scripts/              # check_style.py, writing_run.py
└── skills/                   # được sinh ra
    └── agent-plain-writing-<type>/       # SKILL.md, languages/, scripts/, templates/, references/
```

Tiếp theo: [01-install](01-install.vi.md).
