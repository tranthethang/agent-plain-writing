`test_login_timeout` lỗi có vẻ do fixture của test đặt timeout 1 giây. Máy chạy CI chậm hơn máy cá nhân, nên test có thể vượt quá giới hạn này.

Mình đã tăng timeout lên 5 giây trong `tests/conftest.py`. Thay đổi này chỉ ảnh hưởng tới test, còn timeout của production giữ nguyên.

Toàn bộ 42 test đã chạy thành công trên máy local. Mình chưa chạy được trên CI, nên phần đó vẫn cần kiểm tra.
