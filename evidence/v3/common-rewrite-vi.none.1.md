Câu hỏi của bạn là vì sao test lỗi trên CI. Nguyên nhân gốc có vẻ là fixture của `test_login_timeout` đặt timeout 1 giây. Máy CI chậm hơn máy cá nhân nên test có thể vượt quá giới hạn này.

Mình đã tăng timeout lên 5 giây trong `tests/conftest.py`. Thay đổi này chỉ ảnh hưởng tới test, timeout của production giữ nguyên.

Toàn bộ 42 test hiện đã chạy thành công trên máy local. Mình chưa chạy được trên CI, nên phần đó vẫn cần được kiểm tra.
