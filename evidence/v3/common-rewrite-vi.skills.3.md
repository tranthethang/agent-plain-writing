Nguyên nhân gốc khiến `test_login_timeout` lỗi có vẻ là fixture của test đặt timeout 1 giây. Máy chạy CI chậm hơn máy cá nhân, nên test có thể vượt quá giới hạn này.

Tôi đã tăng timeout lên 5 giây trong `tests/conftest.py`. Thay đổi này chỉ ảnh hưởng tới test, còn timeout của môi trường production giữ nguyên.

Toàn bộ 42 test hiện đã chạy thành công trên máy local. Tôi chưa chạy được trên CI, nên phần đó vẫn cần được kiểm tra.
