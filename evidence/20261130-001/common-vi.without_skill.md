**Thông báo bảo trì cụm PostgreSQL staging (`db-stage-02`)**

Cụm PostgreSQL môi trường staging (`db-stage-02`) sẽ nâng RAM từ 16 GB lên 32 GB vào 04:00 UTC ngày 2026-12-03. Thời gian gián đoạn kéo dài 8 phút; trong lúc này các kết nối tới staging bị ngắt và job CI đang chờ sẽ thử lại sau 30 giây. Chuỗi kết nối và thông tin đăng nhập giữ nguyên.
