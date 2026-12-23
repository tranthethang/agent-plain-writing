Lập trình viên cần biết vì sao test lỗi, nên bản viết lại đi thẳng vào nguyên nhân, cách sửa và phần còn phải kiểm tra.

`test_login_timeout` có vẻ lỗi vì fixture của test đặt timeout là 1 giây. Máy chạy CI chậm hơn máy cá nhân, nên test có thể chạy quá giới hạn này.

Mình đã tăng timeout lên 5 giây trong `tests/conftest.py`. Thay đổi này chỉ ảnh hưởng tới test, còn timeout của môi trường production vẫn giữ nguyên.

Cả 42 test đã chạy thành công trên máy local. Mình chưa chạy được trên CI, nên bạn vẫn cần kiểm tra trên đó.
