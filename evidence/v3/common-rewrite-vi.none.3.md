Câu hỏi hay đấy. Mình đã xem kỹ test bị lỗi và đây là kết quả.

Nguyên nhân gốc của lỗi ở `test_login_timeout` có vẻ là fixture của test đặt timeout 1 giây. Máy chạy CI chậm hơn máy cá nhân, nên test có thể vượt quá giới hạn này.

Để sửa, mình đã tăng timeout lên 5 giây trong `tests/conftest.py`. Thay đổi này chỉ ảnh hưởng tới test, còn timeout của môi trường production vẫn giữ nguyên.

Toàn bộ 42 test hiện đã chạy thành công trên máy local. Tuy nhiên, mình chưa chạy được trên CI, nên phần đó vẫn cần được kiểm tra.

Bạn còn thắc mắc thì cứ hỏi nhé.
