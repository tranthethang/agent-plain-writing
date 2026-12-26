# Bảng từ cấm và cách thay

Danh sách máy đọc nằm ở `banned.txt` cùng thư mục. File này giải thích cách thay. Khi thêm cụm vào một nơi, thêm vào cả hai.

AI đọc file này, không đọc `banned.txt`. Tiêu đề mỗi bảng cho biết loại văn bản áp dụng. *(warn)* đánh dấu cụm mà script chỉ báo cảnh báo, không tính lỗi.

## Cụm "văn AI" (áp dụng mọi loại)

| Cụm | Thay bằng | Ví dụ |
|---|---|---|
| nhằm mục đích | để | "Nhằm mục đích tăng tốc" → "Để chạy nhanh hơn" |
| có thể nói rằng | (bỏ) | Nói thẳng điều đó |
| đóng vai trò quan trọng, đóng vai trò then chốt | nói vai trò cụ thể | "Cache đóng vai trò quan trọng" → "Cache giúp trang tải dưới 1 giây" |
| hãy cùng | (bỏ) | "Hãy cùng tìm hiểu" → vào thẳng nội dung |
| trong thế giới ngày nay, trong thời đại ... | (bỏ) | Mở bài bằng sự việc cụ thể |
| không chỉ ... mà còn *(warn)* | tách thành hai câu | "Không chỉ nhanh mà còn rẻ" → "Nó nhanh. Nó cũng rẻ." |
| toàn diện | nói cụ thể phủ những gì | "Báo cáo toàn diện" → "Báo cáo gồm doanh thu, chi phí, lợi nhuận" |
| tối ưu hóa | nói giảm hoặc tăng cái gì; dùng số từ nguồn, nguồn không có số thì tả chi tiết nhìn thấy được hoặc bỏ từ | "Tối ưu hóa truy vấn" → "Truy vấn giảm từ 3 giây xuống 200 ms" (chỉ khi nguồn có số này) |
| tiến hành, thực hiện việc | động từ trực tiếp | "Tiến hành kiểm tra" → "Kiểm tra" |
| một cách + tính từ *(warn)* | trạng từ trực tiếp hoặc bỏ | "Một cách nhanh chóng" → "nhanh" |
| cho phép người dùng có thể | người dùng có thể | |
| đảm bảo rằng | (bỏ) hoặc "để chắc là" | |
| điều quan trọng cần lưu ý là, cần lưu ý rằng | (bỏ) hoặc in đậm "Chú ý:" | |
| thông qua việc | bằng cách, bằng | |
| như chúng ta đã biết | (bỏ) | |
| bên cạnh đó, ngoài ra *(warn)* | (bỏ) hoặc dùng tiêu đề mục | Tránh mở đầu câu liên tục |
| hạng mục *(warn)* | việc, mục | |
| brief không, brief chưa, trong brief, theo brief | nói thẳng sự việc; trong spec thì viết thành câu hỏi còn mở; nếu không thì bỏ ý đó. Người đọc chưa từng thấy brief | "Brief chưa nêu mức hoàn tiền." → "Mức hoàn tiền là bao nhiêu?" ở mục Câu hỏi còn mở |
| then chốt, vượt trội, đột phá, đáng kinh ngạc | số liệu hoặc chi tiết cụ thể từ nguồn, hoặc bỏ | |
| minh chứng cho, không thể phủ nhận | nói thẳng sự việc | |
| thực sự, cực kỳ | bỏ, hoặc dùng con số từ nguồn | |
| ngày càng phát triển, trên hành trình | bỏ hoặc nêu mốc cụ thể từ nguồn | |
| hãy cùng tìm hiểu, tổng kết lại, nói tóm lại, hy vọng bài viết | bỏ, vào thẳng nội dung hoặc kết bằng một việc cụ thể | |
| trong thời gian tới, về lâu dài | bỏ, hoặc nêu thời hạn từ nguồn | |
| không đơn thuần là, không chỉ đơn giản là | nói thẳng nó là gì | |
| nâng tầm, kiến tạo, khai phá, hiện thực hóa, góp phần *(warn)* | động từ cụ thể (tạo, mở, giúp, làm) | |
| an toàn *(warn)* | tiêu chí đo được | Giữ cảnh báo vì hay gặp trong cụm như "khóa an toàn" |

## Từ mơ hồ trong API design

| Từ | Thay bằng |
|---|---|
| phù hợp *(warn)*, thích hợp | điều kiện cụ thể |
| nếu cần | điều kiện cụ thể, hoặc một câu hỏi còn mở trong spec |
| v.v., và các thứ | liệt kê đủ, hoặc trỏ tới phụ lục |
| nhanh chóng, dễ dàng | con số lấy từ nguồn (ms, số bước). Nguồn không có số thì dùng chi tiết nhìn thấy được, viết câu hỏi còn mở trong spec, hoặc bỏ từ |
| linh hoạt | nói cấu hình được gì, bằng cách nào |
| hiệu quả | tiêu chí đo được |

## Từ hay gặp trong user guide

| Từ | Thay bằng |
|---|---|
| thực hiện, tiến hành | động từ cụ thể: bấm, chọn, nhập |
| cấu hình | cài đặt, thiết lập |

## Cụm của tech-blog và essay

| Cụm | Thay bằng |
|---|---|
| tôi viết blog này để | vào thẳng sự việc hoặc kết luận |
| bài học rút ra:, bài học: | lồng vào đoạn kết tự nhiên, không gắn nhãn |
| lưu ý: | viết thẳng vào mạch bài hoặc bỏ |
| vô cùng | (bỏ) hoặc số liệu có trong nguồn |
| mạnh mẽ | số liệu lấy từ nguồn, hoặc việc nó làm được. Nguồn không có số thì tả chi tiết nhìn thấy được hoặc bỏ từ. "Công cụ mạnh mẽ" → "Công cụ xử lý 10.000 dòng mỗi giây" (chỉ khi nguồn có số này) |
| tận dụng | dùng |
| trong quá trình | khi |
| nhìn chung, tóm lại | (bỏ). Đừng tóm tắt lại điều vừa nói |
| trong bối cảnh *(tech-blog, essay, common)* | bỏ, hoặc nêu tình huống cụ thể |

## Nhãn báo cáo (mọi dòng ngoài khối code)

| Nhãn | Thay bằng |
|---|---|
| kết quả:, giả định:, phỏng đoán: | (bỏ khỏi văn bản). Ghi báo cáo ngoài văn bản, hoặc bỏ nếu không có chỗ nào khác |

## Quy tắc chung

- Script không khớp cụm nằm trong ngoặc kép trên cùng một dòng. Với `user-guide`, script bỏ qua cả chữ in đậm, ví dụ tên nút.
- Cụm bị cấm vẫn dùng được khi **trích nguyên văn** hoặc khi nó là tên riêng.
- Cấm cụm không có nghĩa là cấm ý. Ý "hệ thống nhanh" vẫn cần. Chỉ kèm con số khi nguồn có số. Nếu không, tả chi tiết nhìn thấy được, viết câu hỏi còn mở trong spec, hoặc bỏ từ.
- Thấy mình lặp một cụm từ ba lần trong bài, thay hai lần.
