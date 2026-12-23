# Thông báo bảo trì cụm PostgreSQL môi trường staging (`db-stage-02`)

**Thời gian:** 04:00 UTC ngày 2026-12-03  
**Thời gian gián đoạn:** 8 phút

### Nội dung bảo trì
Cụm PostgreSQL môi trường staging (`db-stage-02`) nâng RAM từ 16 GB lên 32 GB. Quá trình nâng cấp mất 8 phút.

### Ảnh hưởng đối với hệ thống và test tích hợp
- Trong thời gian gián đoạn, các kết nối tới staging bị ngắt.
- Job CI đang chờ sẽ thử lại sau 30 giây.
- Chuỗi kết nối và thông tin đăng nhập giữ nguyên.
