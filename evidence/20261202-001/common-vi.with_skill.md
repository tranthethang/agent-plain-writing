## Nâng RAM cụm PostgreSQL staging

Cụm PostgreSQL `db-stage-02` trên môi trường staging nâng RAM từ 16 GB lên 32 GB lúc 04:00 UTC ngày 2026-12-03. Thời gian gián đoạn kéo dài 8 phút.

Trong lúc nâng cấp, các kết nối tới staging bị ngắt và job CI đang chờ sẽ thử lại sau 30 giây. Chuỗi kết nối và thông tin đăng nhập giữ nguyên.
