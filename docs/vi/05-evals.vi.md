# Evals

`evals/` kiểm thử các skill bằng một agent thật. Đây là bộ nhỏ, không phải benchmark.

| File | Vai trò |
|---|---|
| `cases/` | 18 ca: `tech-blog`, `essay`, `api-design`, `user-guide` và `common`, mỗi loại có `vi`, `en`, `ja`, cộng 3 ca `api-design-speed`. Mọi dữ liệu đều là giả lập |
| `smoke-prompts.md` | Bộ Smoke: 5 prompt để kiểm tra nhanh sau mỗi thay đổi |
| `generate_baseline.py` | Tạo đầu ra nền `without_skill` qua Gemini HTTP API (mặc định `gemini-4-helium`) và xuất gói prompt thủ công `evidence/<run>/prompts.md` dùng chung mẫu |
| `score.py` | Bộ chấm cơ học. Đếm số không có trong ca, và với `api-design` còn báo `tbd_ids`, `tbd_without_question`, `tbd_in_code`, `tbd_duplicate_questions` và `tbd_without_inline` |
| `judge-prompt.md` | Prompt cho AI giám khảo (độ rõ, độ đủ ý, và các kiểm tra ngữ nghĩa theo loại cho `api-design`, `tech-blog`, `essay`, `user-guide` và `common`) |

## Quy trình

Eval gồm hai nhánh dùng chung một mẫu prompt từ `evals/generate_baseline.py`:

- **Nhánh nền (`without_skill`):** `generate_baseline.py` gọi Gemini HTTP API (`GEMINI_API_KEY` từ biến môi trường hoặc `evals/.env`) và ghi `evidence/<run>/<case>.without_skill.md` cùng `evidence/<run>/baseline-meta.json`.
- **Nhánh có skill (`with_skill`):** chạy thủ công các prompt trong `evidence/<run>/prompts.md` bằng Antigravity hoặc Claude Code để tạo `evidence/<run>/<case>.with_skill.md`.

Việc so sánh cặp tự động giữa hai nhánh được tách riêng.

1. Cổng cục bộ: `python3 -m unittest discover -s tests` và `python3 scripts/sync_shared.py --check`.
2. Cài cả năm skill: `npx skills add tranthethang/agent-plain-writing -g`.
3. Tạo gói prompt (không cần API key): `python3 evals/generate_baseline.py --run <run> --prompts-only` (thêm `--all` cho cả 18 ca).
4. Tùy chọn: chạy nhánh nền qua API: `python3 evals/generate_baseline.py --run <run>` (hỗ trợ `--dry-run`, `--force`, `--model`, `--temperature`).
5. Chạy các prompt từ `evidence/<run>/prompts.md` trong IDE agent. Mỗi prompt ghi đầu ra vào `evidence/<run>/<case>.with_skill.md`.
6. Chấm từng đầu ra và lưu kết quả vào `evidence/<run>/results.json`:

```bash
python3 evals/score.py evals/cases/tech-blog-en.md evidence/<run>/tech-blog-en.with_skill.md
python3 evals/score.py evals/cases/tech-blog-en.md evidence/<run>/tech-blog-en.with_skill.md --judge-prompt
```

`evals/README.md` có một script ngắn để chấm mọi đầu ra của một lần chạy vào một file `results.json`.

## Giới hạn trung thực

- Đầu ra các lần chạy được lưu trong `evidence/` và git theo dõi. Mỗi lần chạy có bản tóm tắt riêng trong [evidence/](../../evidence/README.md). Mỗi lần chạy chỉ có điểm cơ học, nên chưa chứng minh skill làm văn bản tốt hơn.
- Các ca trong `evals/cases/` phủ mọi loại văn bản. Mỗi lần chạy phủ những ca nào thì ghi trong `README.md` của lần chạy đó.
- Giám khảo là AI. Điểm của nó chưa được đối chiếu với người đọc thật.
- Các ca dùng dữ liệu giả lập. Muốn thêm ca từ đề bài thật, xem `evals/README.md`.

Tiếp theo: [06-limitations](06-limitations.vi.md).
