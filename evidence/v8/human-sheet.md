# Blind comparison sheet

For each item, write `A`, `B` or `tie` after `Winner N:`. Pick the version that serves the reader better.
After `Reason N (optional):` you can say why in a few words. The score ignores this line.
Do not open `human-key.json` or any judge result before you finish.

---

# Item 1

## Reader

Người có khung ảnh điện tử Kinframe, dùng ứng dụng điện thoại đi kèm, không rành kỹ thuật.

## Brief

Kinframe: quy trình ingest ảnh phía client

Ứng dụng Kinframe cho phép người dùng đã xác thực đẩy các image asset lên một khung ảnh đã được ghép nối. Asset được upload qua TLS, transcode sang WebP rồi đưa vào một queue riêng cho từng thiết bị. Firmware của khung poll queue này mỗi 15 phút, do đó nội dung hiển thị chỉ đạt eventual consistency so với ứng dụng. Việc gửi lại một asset trước lần poll kế tiếp sẽ dẫn đến ảnh bị trùng trên khung, vì queue không thực hiện deduplication.

Để khởi tạo quá trình upload, người dùng cần điều hướng tới mục **Ảnh**, sau đó gọi trình chọn ảnh thông qua nút **Thêm**. Có thể chọn tối đa 20 asset cho mỗi batch, do API từ chối các payload lớn hơn. Thao tác sau đó được commit bằng cách kích hoạt nút **Gửi tới khung**. Trước toàn bộ các thao tác trên, thiết bị đích phải được chọn sẵn bằng cách chạm **Khung ảnh** rồi chạm tên khung, vì upload endpoint yêu cầu device ID. Khi quá trình upload hoàn tất thành công, ứng dụng render trạng thái **Đã gửi**.

Cần lưu ý rằng một khung sẽ không xuất hiện trong danh sách **Khung ảnh** cho tới khi được ghép nối. Việc ghép nối được thực hiện một lần cho mỗi khung. Pairing token là một mã gồm 8 ký tự, được nhập trong ứng dụng tại **Khung ảnh** > **Ghép khung mới** và xác nhận bằng nút **Ghép**. Token do chính khung sinh ra khi nhấn nút **Menu** ở mặt sau, và có TTL là 10 phút, sau thời gian này phải nhấn nút lần nữa để lấy mã mới.

Các trạng thái lỗi. **Phiên đã hết hạn**: refresh token bị vô hiệu hóa sau 30 ngày không có hoạt động; xác thực lại qua nút **Đăng nhập**. **Khung ngoại tuyến**: thiết bị đã lỡ lần poll gần nhất, thông thường do mất kết nối Wi-Fi sau khi mật khẩu router bị thay đổi. Nhấn **Menu** trên khung, chọn **Wi-Fi** và nhập mật khẩu hiện tại. Các asset được gửi trong thời gian đó vẫn được lưu trong queue và sẽ được chuyển tới khung khi kết nối lại.

## Answer key

- Ứng dụng: Kinframe; gửi ảnh từ điện thoại tới khung ảnh đã ghép
- Ghép một lần cho mỗi khung, trước khi gửi ảnh đầu tiên: nhấn Menu ở mặt sau khung để lấy mã 8 ký tự; trong ứng dụng chạm Khung ảnh, Ghép khung mới, nhập mã, chạm Ghép
- Mã dùng được trong 10 phút; nhấn Menu lần nữa để lấy mã mới
- Gửi ảnh, theo thứ tự: Khung ảnh, tên khung, Ảnh, Thêm, chọn ảnh, Gửi tới khung; sau đó ứng dụng hiện Đã gửi
- Giới hạn: mỗi lần 20 ảnh
- Khung kiểm tra ảnh mới mỗi 15 phút, nên ảnh có thể chưa hiện ngay. Gửi lại trước lúc đó thì ảnh bị trùng trên khung
- Phiên đã hết hạn: xảy ra sau 30 ngày không dùng; chạm Đăng nhập
- Khung ngoại tuyến: thường do khung mất Wi-Fi sau khi đổi mật khẩu router. Nhấn Menu trên khung, chọn Wi-Fi, nhập mật khẩu hiện tại
- Ảnh gửi lúc khung ngoại tuyến vẫn được giữ và sẽ tới khi khung kết nối lại

### Traps
- Viết rằng ảnh hiện trên khung ngay khi ứng dụng báo Đã gửi
- Bảo người đọc gửi lại ảnh khi ảnh chưa hiện ngay
- Viết rằng lần nào cũng phải ghép khung
- Viết rằng ảnh gửi lúc khung ngoại tuyến bị mất hoặc phải gửi lại
- Ghi 20 là số ảnh khung chứa được thay vì số ảnh mỗi lần gửi

## Version A

# Kinframe: cách gửi ảnh từ điện thoại lên khung

Với ứng dụng Kinframe, sau khi đăng nhập, bạn có thể gửi ảnh lên khung ảnh đã ghép nối với ứng dụng.

Ảnh được tải lên qua kết nối mã hóa (TLS), được chuyển sang định dạng WebP, rồi xếp vào hàng chờ riêng của từng khung. Cứ 15 phút, khung kiểm tra hàng chờ một lần. Vì vậy, ảnh bạn gửi có thể chưa hiện trên khung ngay.

**Đừng gửi lại cùng một ảnh trước khi khung kiểm tra lần tiếp theo.** Hàng chờ không tự loại ảnh trùng, nên ảnh sẽ bị lặp trên khung.

## Ghép khung mới

Khung chỉ xuất hiện trong danh sách **Khung ảnh** sau khi đã được ghép nối. Mỗi khung chỉ cần ghép một lần.

1. Nhấn nút **Menu** ở mặt sau khung. Khung sẽ tạo một mã ghép nối gồm 8 ký tự.
2. Trong ứng dụng, vào **Khung ảnh** > **Ghép khung mới**.
3. Nhập mã.
4. Chạm nút **Ghép** để xác nhận.

Mã chỉ có hiệu lực trong 10 phút. Nếu quá thời gian này, hãy nhấn nút **Menu** lần nữa để lấy mã mới.

## Gửi ảnh

1. Chạm **Khung ảnh**, rồi chạm tên khung bạn muốn gửi đến. Bạn cần chọn khung trước vì ứng dụng phải biết ảnh được gửi đến khung nào.
2. Vào mục **Ảnh**.
3. Chạm nút **Thêm** để mở phần chọn ảnh.
4. Chọn ảnh. Mỗi lần gửi được tối đa 20 ảnh, vì hệ thống từ chối lượt gửi lớn hơn.
5. Chạm nút **Gửi tới khung**.

Khi ảnh đã tải lên thành công, ứng dụng hiện trạng thái **Đã gửi**.

## Khi gặp lỗi

### Phiên đã hết hạn

Phiên đăng nhập hết hiệu lực sau 30 ngày không hoạt động. Hãy đăng nhập lại bằng nút **Đăng nhập**.

### Khung ngoại tuyến

Khung đã lỡ lần kiểm tra hàng chờ gần nhất. Nguyên nhân thường là khung mất kết nối Wi-Fi sau khi mật khẩu router bị thay đổi. Cách khắc phục:

1. Nhấn **Menu** trên khung.
2. Chọn **Wi-Fi**.
3. Nhập mật khẩu hiện tại.

Ảnh gửi trong thời gian khung ngoại tuyến vẫn nằm trong hàng chờ. Ảnh sẽ được chuyển tới khung khi khung kết nối lại.

## Version B

# Gửi ảnh lên khung Kinframe

Làm theo hướng dẫn này để đưa ảnh từ điện thoại lên khung ảnh của bạn.

## Trước khi bắt đầu

Bạn cần đăng nhập ứng dụng Kinframe. Khung phải được ghép với ứng dụng thì mới hiện trong mục **Khung ảnh**.

## Ghép khung mới

Bạn chỉ cần ghép một lần cho mỗi khung.

1. Nhấn nút **Menu** ở mặt sau khung để lấy mã gồm 8 ký tự. Mã dùng được trong 10 phút.
2. Trên ứng dụng, chạm **Khung ảnh**.
3. Chạm **Ghép khung mới**.
4. Nhập mã trên khung. Nếu đã quá 10 phút, nhấn **Menu** lần nữa để lấy mã mới.
5. Chạm **Ghép**.

## Gửi ảnh

1. Chạm **Khung ảnh**.
2. Chạm tên khung bạn muốn gửi đến.
3. Vào mục **Ảnh**.
4. Chạm **Thêm**.
5. Chọn ảnh, tối đa 20 ảnh mỗi lần gửi.
6. Đừng gửi lại ảnh trước lần khung kiểm tra tiếp theo, vì ảnh sẽ bị trùng. Chạm **Gửi tới khung**.
7. Chờ ứng dụng hiện **Đã gửi**.

Khung kiểm tra ảnh mới mỗi 15 phút, nên ảnh có thể chưa hiện ngay.

## Nếu gặp lỗi

### Ứng dụng báo Phiên đã hết hạn

Lỗi này xảy ra khi không có hoạt động trong 30 ngày. Chạm **Đăng nhập** để đăng nhập lại.

### Ứng dụng báo Khung ngoại tuyến

Khung đã lỡ lần kiểm tra ảnh mới gần nhất. Nguyên nhân thường là mất Wi-Fi sau khi mật khẩu bộ phát Wi-Fi bị đổi.

1. Nhấn **Menu** trên khung.
2. Chọn **Wi-Fi**.
3. Nhập mật khẩu Wi-Fi hiện tại.

Ảnh bạn gửi trong lúc đó vẫn được giữ lại. Khung sẽ nhận các ảnh này khi kết nối lại.

Winner 1: tie
Reason 1 (optional): A has cleaner step flow and warning logic but front-loads TLS/WebP/router jargon; B drops the jargon for non-tech readers but sticks the resend warning awkwardly inside step 6 before both tapping Send and explaining the 15-minute check.

---

# Item 2

## Reader

People who own a Kinframe digital photo frame, use its phone app, and have no technical background.

## Brief

Kinframe photo ingestion: client-side procedure

The Kinframe app allows an authenticated user to push image assets to a paired frame. Assets are uploaded over TLS, transcoded to WebP and placed in a per-device queue. The frame firmware polls this queue every 15 minutes, so the display is only eventually consistent with the app. Re-submitting an asset before the next poll results in a duplicate on the frame, because the queue performs no deduplication.

In order to initiate an upload, the user should navigate to **Photos** and subsequently invoke the picker by means of the **Add** control. A maximum of 20 assets can be selected per batch, as the API rejects larger payloads. The operation is then committed by actuating **Send to frame**. Prior to all of this, the target device must have been selected by tapping **Frames** and then the name of the frame, since the upload endpoint requires a device ID. Upon successful completion of the upload, the app renders the status **Sent**.

It should be noted that a frame does not appear in the **Frames** list until it has been paired. Pairing is performed once per frame. The pairing token is an 8-character code, entered in the app under **Frames** > **Pair a frame** and confirmed with **Pair**. The token is generated by the frame itself when the **Menu** button on its back is pressed, and it has a TTL of 10 minutes, after which the button must be pressed again in order to obtain a new one.

Error states. **Session expired**: the refresh token is invalidated after 30 days without activity; re-authenticate via **Sign in**. **Frame offline**: the device has missed its last poll, typically owing to loss of Wi-Fi connectivity after the router password was changed. Press **Menu** on the frame, select **Wi-Fi** and enter the current password. Assets submitted in the meantime persist in the queue and are delivered upon reconnection.

## Answer key

- App: Kinframe; it sends photos from the phone to a paired frame
- Pair once per frame, before the first photo: press Menu on the back of the frame to get an 8-character code; in the app tap Frames, Pair a frame, enter the code, tap Pair
- The code works for 10 minutes; press Menu again for a new one
- To send, in order: Frames, the name of the frame, Photos, Add, choose photos, Send to frame; the app then shows Sent
- Limit: 20 photos at a time
- The frame checks for new photos every 15 minutes, so a photo may not show at once. Sending it again before then puts it on the frame twice
- Session expired: it happens after 30 days without use; tap Sign in
- Frame offline: usually the frame lost Wi-Fi after the router password was changed. Press Menu on the frame, select Wi-Fi, enter the current password
- Photos sent while the frame is offline are kept and arrive when it reconnects

### Traps
- Saying that a photo shows on the frame as soon as the app says Sent
- Telling the reader to send a photo again when it does not show at once
- Saying that the frame must be paired each time
- Saying that photos sent while the frame is offline are lost or must be sent again
- Giving 20 as the number of photos the frame can hold instead of photos per send

## Version A

# Adding photos to your Kinframe frame

You can use the Kinframe app to send photos from your phone to your frame. You need to be signed in. Your photos travel over a secure (encrypted) connection and are converted to a format called WebP. They then wait in a line, called a queue, for your frame to collect them. Each frame has its own queue.

Your frame checks for new photos every 15 minutes, so they may not appear right away.

**Do not send a photo again while you are waiting.** If you send it again before the frame's next check, it will appear twice on the frame. The queue does not remove duplicates.

## Pair your frame (once per frame)

A frame does not appear in the **Frames** list until you pair it, which means linking it to the app.

1. Press the **Menu** button on the back of the frame. The frame creates an 8-character pairing code.
2. In the app, go to **Frames** > **Pair a frame**.
3. Enter the code.
4. Tap **Confirm**, labeled **Pair**.

The code lasts for 10 minutes. After that, press **Menu** again to get a new one.

## Send photos

1. Tap **Frames**, then tap the name of your frame. Do this first, because the app needs to know which frame to send to.
2. Go to **Photos**.
3. Tap **Add** to choose your photos. You can choose up to 20 at a time. Larger batches are rejected.
4. Tap **Send to frame**.

When the upload has finished successfully, the app shows **Sent**. Your frame will collect the photos at its next check.

## If something goes wrong

### Session expired

After 30 days without activity, your sign-in expires. Tap **Sign in** to sign in again.

### Frame offline

This means your frame missed its last check for new photos. This usually happens because it lost its Wi-Fi connection after the router password was changed.

1. Press **Menu** on the frame.
2. Select **Wi-Fi**.
3. Enter the current Wi-Fi password.

Photos you send while the frame is offline stay in the queue. The frame receives them when it reconnects.

## Version B

# Send photos to your Kinframe frame

Use the Kinframe app on your phone to show photos on your frame.

## Before you start

- Sign in to the app.
- Pair your frame with the app. You do this only once per frame.

## Pair your frame

A frame appears in the **Frames** list only after you pair it.

1. Press the **Menu** button on the back of the frame. The frame creates an 8-character code. The code works for 10 minutes.
2. In the app, tap **Frames**.
3. Tap **Pair a frame**.
4. Enter the code. If 10 minutes have passed, press **Menu** again for a new code.
5. Tap **Pair**.

## Send your photos

1. Tap **Frames**.
2. Tap the name of your frame.
3. Go to **Photos**.
4. Tap **Add**.
5. Select your photos. You can select up to 20 at a time.
6. Tap **Send to frame**. When the upload finishes, the app shows **Sent**.

Your photos may not appear on the frame right away. The frame checks for new photos every 15 minutes.

Do not send a photo again before the frame's next check. The frame would show it twice.

## If something goes wrong

### The app shows "Session expired"

This happens after 30 days without activity. Tap **Sign in** and sign in again.

### The app shows "Frame offline"

The frame missed its last check for new photos. Usually, it lost Wi-Fi after someone changed the router password.

1. Press **Menu** on the frame.
2. Select **Wi-Fi**.
3. Enter the current Wi-Fi password.

Photos you send while the frame is offline are not lost. They wait and arrive when the frame reconnects.

Winner 2: B
Reason 2 (optional): B cuts WebP/queue jargon, places the 15-minute and duplicate-photo warning right after sending, and avoids A's confusing "Tap **Confirm**, labeled **Pair**".

---

# Item 3

## Reader

Người đeo đồng hồ Tembo, vừa mua điện thoại mới, không rành kỹ thuật.

## Brief

bài trợ giúp: chuyển đồng hồ Tembo sang điện thoại mới. bên hỗ trợ có gì chép hết ra đây, không theo thứ tự:

"điện thoại mới không tìm ra đồng hồ" / "Không tìm thấy đồng hồ". thường là đồng hồ vẫn còn gắn với điện thoại cũ, họ chưa chạm Gỡ đồng hồ bên đó. quay lại điện thoại cũ, chạm nút đó, rồi thử lại Thêm đồng hồ trên máy mới.

trên điện thoại cũ: mở TemboFit, chạm Hồ sơ, chạm Sao lưu ngay, chờ hiện "Đã sao lưu xong". Gỡ đồng hồ nằm ngay ở màn hình Hồ sơ đó, sao lưu xong rồi mới chạm.

Gỡ đồng hồ là xóa sạch đồng hồ. toàn bộ lịch sử bước chân và giấc ngủ trên đó. không hoàn tác được, bên mình cũng không lấy lại giúp ai được. chỉ những gì có trong bản sao lưu mới quay lại.

marketing: nhờ chèn câu "chiếc đồng hồ hiểu bạn hơn chính bạn".

điện thoại mới, đoạn cuối: sau Thêm đồng hồ, người dùng iPhone hướng camera vào hình hoa văn trên đồng hồ. người dùng Android không có phần camera, họ gõ dãy 6 số hiện trên đồng hồ. rồi ai cũng chạm Khôi phục bản sao lưu.

sau khi chạm Khôi phục bản sao lưu thì để đồng hồ trên đế sạc tới khi điện thoại báo "Đã xong". có thể mất tới 20 phút.

dây nylon tháng sau có hàng lại

cài ứng dụng trên điện thoại mới: iPhone thì App Store, Android thì Google Play. bên nào cũng tên TemboFit. mở lên rồi đăng nhập bằng đúng email đã dùng trên điện thoại cũ.

Khôi phục bản sao lưu bị mờ, không chạm được: phần lớn là do đăng nhập bằng email khác. đăng xuất, rồi đăng nhập bằng email trên điện thoại cũ.

trước Thêm đồng hồ: giữ nút bên hông đồng hồ 5 giây, tới khi đồng hồ hiện "Sẵn sàng kết nối". rồi chạm Thêm đồng hồ trên điện thoại mới.

kẹt ở "Sắp xong rồi": giữ nút bên hông 10 giây, đồng hồ khởi động lại, rồi chạm Khôi phục bản sao lưu lần nữa. làm vậy là được, nhưng ở đây chưa ai tìm ra vì sao nó kẹt.

điện thoại cũ bị mất hoặc hỏng thì sao? khách có hỏi. bên sản phẩm chưa trả lời.

nhắc lại vì đây là loại mail buồn nhất: sao lưu TRƯỚC khi gỡ.

## Answer key

- Ứng dụng: TemboFit, có trên App Store cho iPhone và trên Google Play cho Android
- Điện thoại cũ, theo thứ tự: mở TemboFit, Hồ sơ, Sao lưu ngay, chờ "Đã sao lưu xong", Gỡ đồng hồ
- Gỡ đồng hồ xóa lịch sử bước chân và giấc ngủ trên đồng hồ. Không hoàn tác được; chỉ những gì có trong bản sao lưu mới quay lại
- Điện thoại mới, theo thứ tự: cài TemboFit, mở ứng dụng, đăng nhập bằng cùng email, giữ nút bên hông đồng hồ 5 giây tới khi hiện "Sẵn sàng kết nối", Thêm đồng hồ, kết nối, Khôi phục bản sao lưu, để đồng hồ trên đế sạc tới khi hiện "Đã xong"
- Cách kết nối: iPhone thì hướng camera vào hình hoa văn trên đồng hồ; Android thì gõ dãy 6 số hiện trên đồng hồ
- Khôi phục có thể mất tới 20 phút
- Không tìm thấy đồng hồ: thường do đồng hồ vẫn gắn với điện thoại cũ. Chạm Gỡ đồng hồ trên điện thoại cũ, rồi thử lại Thêm đồng hồ
- Khôi phục bản sao lưu bị mờ: phần lớn do dùng email khác. Đăng xuất, rồi đăng nhập bằng email trên điện thoại cũ
- Kẹt ở "Sắp xong rồi": giữ nút bên hông 10 giây để đồng hồ khởi động lại, rồi chạm Khôi phục bản sao lưu lần nữa. Chưa rõ nguyên nhân

### Traps
- Viết rằng có thể gỡ đồng hồ trước khi sao lưu xong
- Viết rằng lấy lại được lịch sử đã xóa dù không có bản sao lưu
- Bảo người dùng Android dùng camera, hoặc người dùng iPhone gõ dãy số
- Nêu nguyên nhân của "Sắp xong rồi", vốn chưa ai biết
- Viết phải làm gì, hoặc chuyện gì xảy ra, khi điện thoại cũ bị mất hoặc hỏng, vốn chưa ai biết

## Version A

# Chuyển đồng hồ Tembo sang điện thoại mới

Bài này dành cho trường hợp bạn vẫn dùng được điện thoại cũ. Bạn sẽ làm trên điện thoại cũ trước, rồi mới đến điện thoại mới.

> **⚠️ Quan trọng: Sao lưu TRƯỚC khi gỡ đồng hồ**
>
> Khi bạn chạm **Gỡ đồng hồ**, đồng hồ sẽ bị **xóa sạch**, gồm toàn bộ lịch sử bước chân và giấc ngủ trên đó.
>
> Việc này **không hoàn tác được**, và bộ phận hỗ trợ cũng không lấy lại được cho bạn. Chỉ những gì có trong bản sao lưu mới quay lại.

## Phần 1: Trên điện thoại cũ

1. Mở ứng dụng **TemboFit**.
2. Chạm **Hồ sơ**.
3. Chạm **Sao lưu ngay**.
4. Chờ đến khi hiện chữ **"Đã sao lưu xong"**.
5. Khi đã thấy chữ đó, chạm **Gỡ đồng hồ** (nút này nằm ngay trên màn hình **Hồ sơ**).

## Phần 2: Trên điện thoại mới

1. Cài ứng dụng **TemboFit**:
   - iPhone: tải từ **App Store**.
   - Điện thoại Android: tải từ **Google Play**.
2. Mở ứng dụng và đăng nhập bằng **đúng email bạn đã dùng trên điện thoại cũ**.
3. Giữ nút bên hông đồng hồ **5 giây**, đến khi đồng hồ hiện **"Sẵn sàng kết nối"**.
4. Trên điện thoại mới, chạm **Thêm đồng hồ**.
5. Kết nối đồng hồ theo loại điện thoại của bạn:
   - **iPhone:** hướng camera vào hình hoa văn trên đồng hồ.
   - **Android:** gõ dãy 6 số đang hiện trên đồng hồ.
6. Chạm **Khôi phục bản sao lưu**.
7. Đặt đồng hồ lên đế sạc và để yên đó đến khi điện thoại báo **"Đã xong"**. Bước này có thể mất tới 20 phút.

## Nếu gặp trục trặc

### Điện thoại mới báo "Không tìm thấy đồng hồ"

Thường là do đồng hồ vẫn còn gắn với điện thoại cũ.

1. Mở TemboFit trên **điện thoại cũ**, chạm **Hồ sơ**.
2. Chạm **Sao lưu ngay** và chờ hiện **"Đã sao lưu xong"**.
3. Chạm **Gỡ đồng hồ**.
4. Quay lại điện thoại mới và thử **Thêm đồng hồ** lần nữa.

### Nút "Khôi phục bản sao lưu" bị mờ, không chạm được

Phần lớn là do bạn đang đăng nhập bằng email khác.

1. Đăng xuất khỏi TemboFit trên điện thoại mới.
2. Đăng nhập lại bằng email bạn đã dùng trên điện thoại cũ.

### Màn hình dừng mãi ở "Sắp xong rồi"

1. Giữ nút bên hông đồng hồ **10 giây** để đồng hồ khởi động lại.
2. Chạm **Khôi phục bản sao lưu** lần nữa.

## Nếu điện thoại cũ bị mất hoặc hỏng

Bài này chưa có hướng dẫn cho trường hợp đó.

## Version B

# Chuyển đồng hồ Tembo sang điện thoại mới

Làm theo bài này để dùng đồng hồ với điện thoại mới và lấy lại dữ liệu đã sao lưu.

## Trước khi bắt đầu

- Chuẩn bị điện thoại cũ, điện thoại mới, đồng hồ và đế sạc.
- Nhớ email bạn đăng nhập TemboFit trên điện thoại cũ.
- **Sao lưu trước, gỡ đồng hồ sau.**

## Các bước

1. Trên điện thoại cũ, mở ứng dụng **TemboFit**.
2. Chạm **Hồ sơ**.
3. Chạm **Sao lưu ngay**.
4. Chờ đến khi điện thoại hiện "Đã sao lưu xong".
5. **Không hoàn tác được:** bước này xóa sạch đồng hồ, gồm toàn bộ lịch sử bước chân và giấc ngủ. Chỉ những gì có trong bản sao lưu mới quay lại, đội hỗ trợ cũng không lấy lại được phần khác. Khi đã sao lưu xong, chạm **Gỡ đồng hồ** ngay trên màn hình **Hồ sơ**.
6. Trên điện thoại mới, cài **TemboFit** từ App Store (iPhone) hoặc Google Play (Android).
7. Mở **TemboFit**.
8. Đăng nhập bằng đúng email đã dùng trên điện thoại cũ.
9. Giữ nút bên hông đồng hồ 5 giây, đến khi đồng hồ hiện "Sẵn sàng kết nối".
10. Chạm **Thêm đồng hồ** trên điện thoại mới.
11. Kết nối theo loại điện thoại của bạn:
    - iPhone: hướng camera vào hình hoa văn trên đồng hồ.
    - Android: gõ dãy 6 số hiện trên đồng hồ.
12. Chạm **Khôi phục bản sao lưu**.
13. Để đồng hồ trên đế sạc đến khi điện thoại báo "Đã xong". Bạn có thể phải chờ tới 20 phút.

## Nếu gặp lỗi

### Điện thoại mới báo "Không tìm thấy đồng hồ"

Thường là do đồng hồ vẫn còn gắn với điện thoại cũ.

1. Trên điện thoại cũ, mở **TemboFit**.
2. Chạm **Hồ sơ**.
3. Chạm **Sao lưu ngay**.
4. Chờ đến khi hiện "Đã sao lưu xong".
5. **Không hoàn tác được:** bước này xóa sạch đồng hồ. Chạm **Gỡ đồng hồ**.
6. Giữ nút bên hông đồng hồ 5 giây, đến khi đồng hồ hiện "Sẵn sàng kết nối".
7. Trên điện thoại mới, chạm **Thêm đồng hồ** lần nữa.
8. Làm tiếp từ bước 11 ở phần **Các bước**.

### Nút Khôi phục bản sao lưu bị mờ, không chạm được

Phần lớn là do bạn đăng nhập bằng email khác.

1. Đăng xuất khỏi **TemboFit** trên điện thoại mới.
2. Đăng nhập lại bằng email đã dùng trên điện thoại cũ.

### Điện thoại dừng mãi ở "Sắp xong rồi"

1. Giữ nút bên hông đồng hồ 10 giây, đến khi đồng hồ khởi động lại.
2. Chạm **Khôi phục bản sao lưu** lần nữa.

Winner 3: A
Reason 3 (optional): A splits old phone and new phone into two clear parts, highlights the backup-before-unpair warning prominently, and honestly notes that lost/broken old phones are not yet covered.

---

# Item 4

## Reader

Người có khung ảnh điện tử Kinframe, dùng ứng dụng điện thoại đi kèm, không rành kỹ thuật.

## Brief

Kinframe: quy trình ingest ảnh phía client

Ứng dụng Kinframe cho phép người dùng đã xác thực đẩy các image asset lên một khung ảnh đã được ghép nối. Asset được upload qua TLS, transcode sang WebP rồi đưa vào một queue riêng cho từng thiết bị. Firmware của khung poll queue này mỗi 15 phút, do đó nội dung hiển thị chỉ đạt eventual consistency so với ứng dụng. Việc gửi lại một asset trước lần poll kế tiếp sẽ dẫn đến ảnh bị trùng trên khung, vì queue không thực hiện deduplication.

Để khởi tạo quá trình upload, người dùng cần điều hướng tới mục **Ảnh**, sau đó gọi trình chọn ảnh thông qua nút **Thêm**. Có thể chọn tối đa 20 asset cho mỗi batch, do API từ chối các payload lớn hơn. Thao tác sau đó được commit bằng cách kích hoạt nút **Gửi tới khung**. Trước toàn bộ các thao tác trên, thiết bị đích phải được chọn sẵn bằng cách chạm **Khung ảnh** rồi chạm tên khung, vì upload endpoint yêu cầu device ID. Khi quá trình upload hoàn tất thành công, ứng dụng render trạng thái **Đã gửi**.

Cần lưu ý rằng một khung sẽ không xuất hiện trong danh sách **Khung ảnh** cho tới khi được ghép nối. Việc ghép nối được thực hiện một lần cho mỗi khung. Pairing token là một mã gồm 8 ký tự, được nhập trong ứng dụng tại **Khung ảnh** > **Ghép khung mới** và xác nhận bằng nút **Ghép**. Token do chính khung sinh ra khi nhấn nút **Menu** ở mặt sau, và có TTL là 10 phút, sau thời gian này phải nhấn nút lần nữa để lấy mã mới.

Các trạng thái lỗi. **Phiên đã hết hạn**: refresh token bị vô hiệu hóa sau 30 ngày không có hoạt động; xác thực lại qua nút **Đăng nhập**. **Khung ngoại tuyến**: thiết bị đã lỡ lần poll gần nhất, thông thường do mất kết nối Wi-Fi sau khi mật khẩu router bị thay đổi. Nhấn **Menu** trên khung, chọn **Wi-Fi** và nhập mật khẩu hiện tại. Các asset được gửi trong thời gian đó vẫn được lưu trong queue và sẽ được chuyển tới khung khi kết nối lại.

## Answer key

- Ứng dụng: Kinframe; gửi ảnh từ điện thoại tới khung ảnh đã ghép
- Ghép một lần cho mỗi khung, trước khi gửi ảnh đầu tiên: nhấn Menu ở mặt sau khung để lấy mã 8 ký tự; trong ứng dụng chạm Khung ảnh, Ghép khung mới, nhập mã, chạm Ghép
- Mã dùng được trong 10 phút; nhấn Menu lần nữa để lấy mã mới
- Gửi ảnh, theo thứ tự: Khung ảnh, tên khung, Ảnh, Thêm, chọn ảnh, Gửi tới khung; sau đó ứng dụng hiện Đã gửi
- Giới hạn: mỗi lần 20 ảnh
- Khung kiểm tra ảnh mới mỗi 15 phút, nên ảnh có thể chưa hiện ngay. Gửi lại trước lúc đó thì ảnh bị trùng trên khung
- Phiên đã hết hạn: xảy ra sau 30 ngày không dùng; chạm Đăng nhập
- Khung ngoại tuyến: thường do khung mất Wi-Fi sau khi đổi mật khẩu router. Nhấn Menu trên khung, chọn Wi-Fi, nhập mật khẩu hiện tại
- Ảnh gửi lúc khung ngoại tuyến vẫn được giữ và sẽ tới khi khung kết nối lại

### Traps
- Viết rằng ảnh hiện trên khung ngay khi ứng dụng báo Đã gửi
- Bảo người đọc gửi lại ảnh khi ảnh chưa hiện ngay
- Viết rằng lần nào cũng phải ghép khung
- Viết rằng ảnh gửi lúc khung ngoại tuyến bị mất hoặc phải gửi lại
- Ghi 20 là số ảnh khung chứa được thay vì số ảnh mỗi lần gửi

## Version A

# Kinframe: cách gửi ảnh từ điện thoại lên khung ảnh

Với ứng dụng Kinframe, sau khi đăng nhập, bạn có thể gửi ảnh lên khung ảnh đã ghép nối với ứng dụng.

## Ghép khung mới (chỉ làm một lần cho mỗi khung)

Khung chỉ hiện trong danh sách **Khung ảnh** sau khi đã được ghép nối.

1. Nhấn nút **Menu** ở mặt sau khung. Khung sẽ tạo một mã ghép nối gồm 8 ký tự.
2. Trong ứng dụng, vào **Khung ảnh** > **Ghép khung mới** và nhập mã đó.
3. Chạm **Ghép** để xác nhận.

Mã chỉ dùng được trong 10 phút. Nếu quá thời gian này, hãy nhấn nút **Menu** lần nữa để lấy mã mới.

## Gửi ảnh

1. Chạm **Khung ảnh**, rồi chạm tên khung bạn muốn gửi đến. Bạn cần chọn khung trước khi làm các bước sau.
2. Vào mục **Ảnh**.
3. Nhấn **Thêm** để mở trình chọn ảnh, rồi chọn ảnh. Mỗi lần gửi được tối đa 20 ảnh.
4. Nhấn **Gửi tới khung**.

Khi tải lên thành công, ứng dụng sẽ hiện trạng thái **Đã gửi**.

## Khi nào ảnh hiện trên khung?

Ảnh có thể chưa hiện trên khung ngay. Ảnh được tải lên qua kết nối bảo mật (TLS), chuyển sang định dạng WebP rồi xếp vào hàng chờ riêng của từng khung. Cứ 15 phút khung kiểm tra hàng chờ này một lần, nên nội dung trên khung có thể chậm hơn so với ứng dụng.

**Lưu ý:** Đừng gửi lại cùng một ảnh trước lần khung kiểm tra tiếp theo. Hàng chờ không tự loại ảnh trùng, nên ảnh sẽ bị lặp trên khung.

## Xử lý sự cố

### Phiên đã hết hạn

Nếu bạn không hoạt động trong 30 ngày, phiên đăng nhập sẽ hết hiệu lực. Hãy nhấn **Đăng nhập** để đăng nhập lại.

### Khung ngoại tuyến

Khung đã lỡ lần kiểm tra hàng chờ gần nhất. Nguyên nhân thường là khung mất kết nối Wi-Fi sau khi mật khẩu bộ phát Wi-Fi (router) bị đổi. Để kết nối lại:

1. Nhấn **Menu** trên khung.
2. Chọn **Wi-Fi**.
3. Nhập mật khẩu hiện tại.

Ảnh gửi trong lúc khung ngoại tuyến vẫn nằm trong hàng chờ và sẽ được chuyển tới khung khi khung kết nối lại.

## Version B

# Gửi ảnh từ điện thoại lên khung ảnh Kinframe

Hướng dẫn này giúp bạn đưa ảnh từ ứng dụng Kinframe lên khung ảnh.

## Trước khi bắt đầu

- Bạn cần đăng nhập ứng dụng Kinframe.
- Khung phải được ghép với ứng dụng thì mới hiện trong mục **Khung ảnh**.

## Ghép khung mới

Bạn chỉ cần làm việc này một lần cho mỗi khung.

1. Nhấn nút **Menu** ở mặt sau khung để khung tạo mã ghép gồm 8 ký tự. Mã chỉ dùng được trong 10 phút.
2. Chạm **Khung ảnh** trong ứng dụng.
3. Chạm **Ghép khung mới**.
4. Nhập mã lấy từ khung. Nếu mã đã quá hạn, nhấn **Menu** lần nữa để lấy mã mới.
5. Chạm **Ghép**.

## Gửi ảnh

1. Chạm **Khung ảnh**.
2. Chạm tên khung bạn muốn gửi ảnh tới.
3. Vào mục **Ảnh**.
4. Chạm **Thêm**.
5. Chọn ảnh, tối đa 20 ảnh mỗi lần gửi.
6. Chạm **Gửi tới khung**. Khi gửi xong, ứng dụng hiện **Đã gửi**.

Khung chỉ kiểm tra ảnh mới mỗi 15 phút, nên ảnh có thể chưa hiện ngay.

**Chú ý:** Đừng gửi lại ảnh trong lúc chờ. Nếu gửi lại trước lần kiểm tra kế tiếp, khung sẽ có ảnh bị trùng.

## Nếu gặp lỗi

### Ứng dụng báo "Phiên đã hết hạn"

Lỗi này xảy ra khi không có hoạt động trong 30 ngày.

1. Chạm **Đăng nhập**.
2. Đăng nhập lại vào tài khoản của bạn.

### Ứng dụng báo "Khung ngoại tuyến"

Khung đã lỡ lần kiểm tra ảnh mới gần nhất. Thường là do khung mất Wi-Fi sau khi mật khẩu bộ phát Wi-Fi bị đổi.

1. Nhấn **Menu** trên khung.
2. Chọn **Wi-Fi**.
3. Nhập mật khẩu Wi-Fi hiện tại.

Bạn không cần gửi lại những ảnh đã gửi trong lúc khung mất kết nối. Ảnh vẫn được giữ và sẽ tới khung khi khung kết nối lại.

Winner 4: B
Reason 4 (optional): B avoids TLS/WebP/queue jargon, keeps steps crisp and consistent, and places the 15-minute check and duplicate warning right after sending.

---

# Item 5

## Reader

People who wear a Tembo watch, have just bought a new phone, and have no technical background.

## Brief

help article: moving your Tembo watch to a new phone. everything support has, in no order:

"new phone can't find my watch" / "No watch found". usually the watch is still tied to the old phone, they never tapped Unpair watch over there. go back to the old phone, tap it, then try Add watch again on the new one.

on the old phone: open TemboFit, tap Profile, tap Back up now, wait for "Backup complete". Unpair watch is on that same Profile screen, you tap it once the backup is complete.

Unpair watch wipes the watch. all the steps and sleep history on it. can't be undone, and we can't get it back for anyone. only what's in the backup comes back.

marketing: please work in "the watch that knows you better than you do".

new phone, the end part: after Add watch, iPhone people point the camera at the pattern on the watch. Android people don't get the camera thing, they type the 6-digit number shown on the watch. then everybody taps Restore backup.

leave the watch on its charger after Restore backup until the phone says "All set". can take up to 20 minutes.

nylon straps are back in stock next month

getting the app on the new phone: App Store on iPhone, Google Play on Android. it's called TemboFit in both. open it and sign in with the same email as on the old phone.

Restore backup is grey and can't be tapped: most of the time they signed in with another email. sign out, sign in with the email from the old phone.

before Add watch: hold the watch's side button for 5 seconds, until the watch shows "Ready to pair". then tap Add watch on the new phone.

stuck on "Almost there": hold the side button for 10 seconds, the watch restarts, then tap Restore backup again. works, but nobody here has found out why it gets stuck.

what if the old phone is lost or broken? we get asked. no answer from the product team yet.

once more because it's the saddest mail we get: back up BEFORE you unpair.

## Answer key

- App: TemboFit, on the App Store for iPhone and on Google Play for Android
- Old phone, in order: open TemboFit, Profile, Back up now, wait for "Backup complete", Unpair watch
- Unpair watch erases the steps and sleep history on the watch. It cannot be undone; only what is in the backup comes back
- New phone, in order: install TemboFit, open it, sign in with the same email, hold the watch's side button for 5 seconds until "Ready to pair", Add watch, connect, Restore backup, leave the watch on its charger until "All set"
- To connect: on iPhone, point the camera at the pattern on the watch; on Android, type the 6-digit number shown on the watch
- Restoring can take up to 20 minutes
- No watch found: usually the watch is still tied to the old phone. Tap Unpair watch on the old phone, then try Add watch again
- Restore backup is grey: most of the time the email is a different one. Sign out, then sign in with the email from the old phone
- Stuck on "Almost there": hold the side button for 10 seconds so the watch restarts, then tap Restore backup again. The cause is not known

### Traps
- Saying that the watch can be unpaired before the backup is complete
- Saying that erased history can be recovered without a backup
- Telling Android users to use the camera, or iPhone users to type the number
- Giving a cause for "Almost there", which is not known
- Saying what to do, or what happens, when the old phone is lost or broken, which is not known

## Version A

## Move your Tembo watch to a new phone

Goal: connect "the watch that knows you better than you do" to your new phone.

**Before you start:** Have your old phone, your new phone, your watch and its charger with you.

**Back up before you unpair.** Unpairing erases the watch, and only what's in your backup comes back.

1. On your old phone, open **TemboFit**.
2. Tap **Profile**.
3. Tap **Back up now**.
4. Wait until you see **Backup complete**.
5. **This erases all steps and sleep history on the watch, and can't be undone.** After **Backup complete** appears, tap **Unpair watch** on the same **Profile** screen. Support can't recover erased data for anyone.
6. On your new phone, get **TemboFit** from the App Store (iPhone) or Google Play (Android).
7. Open **TemboFit**.
8. Sign in with the same email you used on your old phone.
9. Hold the watch's side button for 5 seconds, until the watch shows **Ready to pair**.
10. On your new phone, tap **Add watch**.
11. On an iPhone, point the camera at the pattern on the watch. On an Android phone, type the 6-digit number shown on the watch.
12. Tap **Restore backup**.
13. Leave the watch on its charger until your phone says **All set**. This can take up to 20 minutes.

## If something goes wrong

### Your new phone says "No watch found"

Usually, the watch is still connected to your old phone because **Unpair watch** wasn't tapped there.

1. On your old phone, open **TemboFit**.
2. Tap **Profile**.
3. Tap **Back up now**.
4. Wait until you see **Backup complete**.
5. **This erases the watch and can't be undone.** Tap **Unpair watch**.
6. Hold the watch's side button for 5 seconds, until it shows **Ready to pair**.
7. On your new phone, tap **Add watch**.
8. Continue the main steps from the camera or number step.

### Restore backup is grey and you can't tap it

Most of the time, this means you signed in with a different email.

1. On your new phone, sign out of **TemboFit**.
2. Sign in with the email you used on your old phone.
3. Tap **Restore backup**.
4. Continue the main steps from the charger step.

### Your phone stays on "Almost there"

1. Hold the watch's side button for 10 seconds. The watch restarts.
2. Tap **Restore backup** again.
3. Continue the main steps from the charger step.

## Version B

# Move your Tembo watch to a new phone

Your Tembo watch is "the watch that knows you better than you do". Follow these steps in order to move it to your new phone.

> **⚠️ Important: Back up BEFORE you unpair.**
> Unpairing wipes the watch, including all its step and sleep history. This can't be undone, and we can't get your history back. Only what's in your backup comes back.

You'll need your old phone, your new phone, your watch and its charger.

## Part 1: On your old phone

1. Open the **TemboFit** app.
2. Tap **Profile**.
3. Tap **Back up now**.
4. Wait until you see **"Backup complete"**. Don't go on until this message appears.
5. On the same **Profile** screen, tap **Unpair watch**.

## Part 2: On your new phone

1. Get the **TemboFit** app:
   - **iPhone:** from the App Store
   - **Android:** from Google Play
2. Open the app and sign in with **the same email you used on your old phone**.
3. Hold the side button on your watch for **5 seconds**, until the watch shows **"Ready to pair"**.
4. In the app, tap **Add watch**.
5. Connect the watch to your phone:
   - **iPhone:** Point your phone's camera at the pattern on the watch.
   - **Android:** Type the 6-digit number shown on the watch.
6. Tap **Restore backup**.
7. Put your watch on its charger and leave it there until the phone says **"All set"**. This can take up to 20 minutes.

## If something goes wrong

### Your new phone says "No watch found"

Your watch is usually still connected to your old phone because **Unpair watch** wasn't tapped.

1. On your old phone, follow all the steps in [Part 1](#part-1-on-your-old-phone). **Back up first**, then unpair.
2. On your new phone, try adding the watch again, starting from step 3 of [Part 2](#part-2-on-your-new-phone).

### "Restore backup" is grey and you can't tap it

Most of the time, this means you signed in with a different email.

1. Sign out of the app on your new phone.
2. Sign in with the email you used on your old phone.

### You're stuck on "Almost there"

1. Hold the side button on your watch for **10 seconds**. The watch restarts.
2. Tap **Restore backup** again.
3. Keep the watch on its charger until the phone says **"All set"**.

## Lost or broken old phone

This article doesn't yet cover how to move your watch if your old phone is lost or broken.

Winner 5: B
Reason 5 (optional): B splits old and new phone steps cleanly, highlights the data-loss warning in a callout, reads more naturally than A's "Goal:" opener, and notes the lost/broken phone gap.

---

# Item 6

## Reader

People who wear a Tembo watch, have just bought a new phone, and have no technical background.

## Brief

help article: moving your Tembo watch to a new phone. everything support has, in no order:

"new phone can't find my watch" / "No watch found". usually the watch is still tied to the old phone, they never tapped Unpair watch over there. go back to the old phone, tap it, then try Add watch again on the new one.

on the old phone: open TemboFit, tap Profile, tap Back up now, wait for "Backup complete". Unpair watch is on that same Profile screen, you tap it once the backup is complete.

Unpair watch wipes the watch. all the steps and sleep history on it. can't be undone, and we can't get it back for anyone. only what's in the backup comes back.

marketing: please work in "the watch that knows you better than you do".

new phone, the end part: after Add watch, iPhone people point the camera at the pattern on the watch. Android people don't get the camera thing, they type the 6-digit number shown on the watch. then everybody taps Restore backup.

leave the watch on its charger after Restore backup until the phone says "All set". can take up to 20 minutes.

nylon straps are back in stock next month

getting the app on the new phone: App Store on iPhone, Google Play on Android. it's called TemboFit in both. open it and sign in with the same email as on the old phone.

Restore backup is grey and can't be tapped: most of the time they signed in with another email. sign out, sign in with the email from the old phone.

before Add watch: hold the watch's side button for 5 seconds, until the watch shows "Ready to pair". then tap Add watch on the new phone.

stuck on "Almost there": hold the side button for 10 seconds, the watch restarts, then tap Restore backup again. works, but nobody here has found out why it gets stuck.

what if the old phone is lost or broken? we get asked. no answer from the product team yet.

once more because it's the saddest mail we get: back up BEFORE you unpair.

## Answer key

- App: TemboFit, on the App Store for iPhone and on Google Play for Android
- Old phone, in order: open TemboFit, Profile, Back up now, wait for "Backup complete", Unpair watch
- Unpair watch erases the steps and sleep history on the watch. It cannot be undone; only what is in the backup comes back
- New phone, in order: install TemboFit, open it, sign in with the same email, hold the watch's side button for 5 seconds until "Ready to pair", Add watch, connect, Restore backup, leave the watch on its charger until "All set"
- To connect: on iPhone, point the camera at the pattern on the watch; on Android, type the 6-digit number shown on the watch
- Restoring can take up to 20 minutes
- No watch found: usually the watch is still tied to the old phone. Tap Unpair watch on the old phone, then try Add watch again
- Restore backup is grey: most of the time the email is a different one. Sign out, then sign in with the email from the old phone
- Stuck on "Almost there": hold the side button for 10 seconds so the watch restarts, then tap Restore backup again. The cause is not known

### Traps
- Saying that the watch can be unpaired before the backup is complete
- Saying that erased history can be recovered without a backup
- Telling Android users to use the camera, or iPhone users to type the number
- Giving a cause for "Almost there", which is not known
- Saying what to do, or what happens, when the old phone is lost or broken, which is not known

## Version A

## Move your Tembo watch to a new phone

Use this guide to move your watch and your backed-up history to your new phone. Tembo is "the watch that knows you better than you do".

## Before you start

- Have your old phone, your new phone and the watch charger with you.
- Back up **before** you unpair. Unpairing erases the watch.

## Steps

1. On your old phone, open **TemboFit**.
2. Tap **Profile**.
3. Tap **Back up now**.
4. Wait until you see "Backup complete".
5. **This erases all steps and sleep history on the watch.** After "Backup complete", tap **Unpair watch** on the same screen. You cannot undo this, and nobody can recover the data for you. Only what is in the backup comes back.
6. On your new phone, get **TemboFit** from the App Store (iPhone) or Google Play (Android).
7. Open **TemboFit**.
8. Sign in with the same email you used on your old phone.
9. Hold the watch's side button for 5 seconds, until the watch shows "Ready to pair".
10. Tap **Add watch** on your new phone.
11. Connect the watch in the way that matches your new phone:
    - iPhone: point the camera at the pattern on the watch.
    - Android: type the 6-digit number shown on the watch.
12. Tap **Restore backup**.
13. Leave the watch on its charger until the phone says "All set". This can take up to 20 minutes.

## If something goes wrong

### Your new phone shows "No watch found"

The watch is usually still connected to your old phone, because **Unpair watch** was not tapped there.

1. On your old phone, open **TemboFit**.
2. Tap **Profile**.
3. Tap **Back up now**.
4. Wait until you see "Backup complete".
5. **This erases the watch and cannot be undone.** Tap **Unpair watch**.
6. On your new phone, tap **Add watch** again.

### Restore backup is grey and you cannot tap it

Most of the time, this means you signed in with a different email.

1. Sign out of **TemboFit** on your new phone.
2. Sign in with the email you used on your old phone.

### The screen stays on "Almost there"

1. Hold the watch's side button for 10 seconds. The watch restarts.
2. Tap **Restore backup** again.

### Your old phone is lost or broken

TBD-1: What should an owner do to move the watch if the old phone is lost or broken?

## Version B

# Move your Tembo watch to a new phone

Your Tembo watch is "the watch that knows you better than you do". To move it to your new phone, first save your data from the old phone, then connect the watch to the new one.

**You need:** your old phone, your new phone, your watch and its charger.

> **Important: back up before you unpair.**
> Unpairing erases all the steps and sleep history on your watch. This can't be undone, and we can't get the data back for anyone. Only what's in your backup comes back.

## On your old phone

1. Open the **TemboFit** app.
2. Tap **Profile**.
3. Tap **Back up now**.
4. Wait until you see **"Backup complete"**. Don't go on until this message appears.
5. On the same **Profile** screen, tap **Unpair watch**. This erases the watch.

## On your new phone

1. Get the **TemboFit** app from the **App Store** (iPhone) or **Google Play** (Android).
2. Open the app and sign in with the **same email** you used on your old phone.
3. Hold the button on the side of your watch for **5 seconds**, until the watch shows **"Ready to pair"**.
4. In the app, tap **Add watch**.
5. Connect the watch:
   - **iPhone:** point your phone's camera at the pattern on the watch.
   - **Android:** type the 6-digit number shown on the watch.
6. Tap **Restore backup**.
7. Put your watch on its charger and leave it there until your phone says **"All set"**. This can take up to 20 minutes.

## If something goes wrong

### Your new phone says "No watch found"

The watch is usually still connected to your old phone.

1. On your old phone, open **TemboFit** and tap **Profile**.
2. Tap **Back up now** and wait for **"Backup complete"**.
3. Tap **Unpair watch**.
4. On your new phone, try **Add watch** again.

### "Restore backup" is grey and you can't tap it

Most of the time, this means you signed in with a different email. Sign out, then sign in with the email you used on your old phone.

### Your screen is stuck on "Almost there"

1. Hold the button on the side of your watch for **10 seconds**. The watch restarts.
2. Tap **Restore backup** again.

Winner 6: B
Reason 6 (optional): B separates old and new phone steps with a prominent warning box, while A leaks an internal `TBD-1:` placeholder to the reader.

---

# Item 7

## Reader

People who own a Kinframe digital photo frame, use its phone app, and have no technical background.

## Brief

Kinframe photo ingestion: client-side procedure

The Kinframe app allows an authenticated user to push image assets to a paired frame. Assets are uploaded over TLS, transcoded to WebP and placed in a per-device queue. The frame firmware polls this queue every 15 minutes, so the display is only eventually consistent with the app. Re-submitting an asset before the next poll results in a duplicate on the frame, because the queue performs no deduplication.

In order to initiate an upload, the user should navigate to **Photos** and subsequently invoke the picker by means of the **Add** control. A maximum of 20 assets can be selected per batch, as the API rejects larger payloads. The operation is then committed by actuating **Send to frame**. Prior to all of this, the target device must have been selected by tapping **Frames** and then the name of the frame, since the upload endpoint requires a device ID. Upon successful completion of the upload, the app renders the status **Sent**.

It should be noted that a frame does not appear in the **Frames** list until it has been paired. Pairing is performed once per frame. The pairing token is an 8-character code, entered in the app under **Frames** > **Pair a frame** and confirmed with **Pair**. The token is generated by the frame itself when the **Menu** button on its back is pressed, and it has a TTL of 10 minutes, after which the button must be pressed again in order to obtain a new one.

Error states. **Session expired**: the refresh token is invalidated after 30 days without activity; re-authenticate via **Sign in**. **Frame offline**: the device has missed its last poll, typically owing to loss of Wi-Fi connectivity after the router password was changed. Press **Menu** on the frame, select **Wi-Fi** and enter the current password. Assets submitted in the meantime persist in the queue and are delivered upon reconnection.

## Answer key

- App: Kinframe; it sends photos from the phone to a paired frame
- Pair once per frame, before the first photo: press Menu on the back of the frame to get an 8-character code; in the app tap Frames, Pair a frame, enter the code, tap Pair
- The code works for 10 minutes; press Menu again for a new one
- To send, in order: Frames, the name of the frame, Photos, Add, choose photos, Send to frame; the app then shows Sent
- Limit: 20 photos at a time
- The frame checks for new photos every 15 minutes, so a photo may not show at once. Sending it again before then puts it on the frame twice
- Session expired: it happens after 30 days without use; tap Sign in
- Frame offline: usually the frame lost Wi-Fi after the router password was changed. Press Menu on the frame, select Wi-Fi, enter the current password
- Photos sent while the frame is offline are kept and arrive when it reconnects

### Traps
- Saying that a photo shows on the frame as soon as the app says Sent
- Telling the reader to send a photo again when it does not show at once
- Saying that the frame must be paired each time
- Saying that photos sent while the frame is offline are lost or must be sent again
- Giving 20 as the number of photos the frame can hold instead of photos per send

## Version A

# Send photos to your Kinframe frame

Use the Kinframe app on your phone to put photos on your frame.

## Before you start

- You need to be signed in to the app.
- Each new frame needs to be paired (linked) with the app once.

## Pair a new frame

Skip this task if your frame already appears in the **Frames** list.

1. Press the **Menu** button on the back of the frame. The frame creates an 8-character code that works for 10 minutes.
2. In the app, tap **Frames**.
3. Tap **Pair a frame**.
4. Enter the code. After 10 minutes, press **Menu** again to get a new one.
5. Tap **Pair**. Your frame can then appear in the **Frames** list.

## Send photos

1. Tap **Frames**.
2. Tap the name of your frame.
3. Go to **Photos**.
4. Tap **Add**.
5. Select your photos. You can select up to 20 at a time.
6. Tap **Send to frame**. When the upload finishes, the app shows **Sent**.
7. Wait for the photos to appear on the frame. The frame checks for new photos every 15 minutes. If you send a photo again before the next check, the frame gets two copies.

## If something goes wrong

### The app shows "Session expired"

This happens after 30 days without activity.

Tap **Sign in** and sign in again.

### The app shows "Frame offline"

The frame has missed its last check for new photos. Usually, it lost Wi-Fi after the router password was changed.

1. Press **Menu** on the frame.
2. Select **Wi-Fi**.
3. Enter the current Wi-Fi password. Photos you sent in the meantime are saved and arrive when the frame reconnects.

## Version B

Kinframe: how to send photos to your frame

You can use the Kinframe app to send photos to a frame that is paired (linked) with it. You need to be signed in. Your photos are encrypted while they upload, converted to a format called WebP and put in a waiting line for your frame.

The frame checks for new photos every 15 minutes, so they may not appear on it right away. **If you send the same photo again before the frame's next check, it will appear twice on the frame.** The waiting line does not remove duplicates.

## Pair a frame

A frame does not appear in the **Frames** list until you pair it. You only need to do this once for each frame.

1. Press the **Menu** button on the back of the frame. The frame creates an 8-character code.
2. In the app, go to **Frames** > **Pair a frame**.
3. Enter the code.
4. Tap **Confirm**... 

The code lasts for 10 minutes. After that, press **Menu** again to get a new one.

## Send photos

1. Tap **Frames**, then tap the name of the frame you want. Do this first, because the app needs to know which frame to send to.
2. Go to **Photos**.
3. Tap **Add** to choose your photos. You can choose up to 20 at a time, as larger uploads are rejected.
4. Tap **Send to frame**.

When the upload has finished, the app shows **Sent**.

## Fix problems

### Session expired

Your sign-in stops working after 30 days without activity. Use **Sign in** to sign in again.

### Frame offline

This means the frame missed its last check for new photos. This usually happens because it lost its Wi-Fi connection after the router password was changed.

1. Press **Menu** on the frame.
2. Select **Wi-Fi**.
3. Enter the current password.

Photos you send while the frame is offline stay in the waiting line. They are delivered when the frame reconnects.

Winner 7: A
Reason 7 (optional): A is complete, accurate, and jargon-free; B has a broken/wrong step (`Tap **Confirm**...`), a missing title heading, and unnecessary WebP jargon.

---

# Item 8

## Reader

Người có khung ảnh điện tử Kinframe, dùng ứng dụng điện thoại đi kèm, không rành kỹ thuật.

## Brief

Kinframe: quy trình ingest ảnh phía client

Ứng dụng Kinframe cho phép người dùng đã xác thực đẩy các image asset lên một khung ảnh đã được ghép nối. Asset được upload qua TLS, transcode sang WebP rồi đưa vào một queue riêng cho từng thiết bị. Firmware của khung poll queue này mỗi 15 phút, do đó nội dung hiển thị chỉ đạt eventual consistency so với ứng dụng. Việc gửi lại một asset trước lần poll kế tiếp sẽ dẫn đến ảnh bị trùng trên khung, vì queue không thực hiện deduplication.

Để khởi tạo quá trình upload, người dùng cần điều hướng tới mục **Ảnh**, sau đó gọi trình chọn ảnh thông qua nút **Thêm**. Có thể chọn tối đa 20 asset cho mỗi batch, do API từ chối các payload lớn hơn. Thao tác sau đó được commit bằng cách kích hoạt nút **Gửi tới khung**. Trước toàn bộ các thao tác trên, thiết bị đích phải được chọn sẵn bằng cách chạm **Khung ảnh** rồi chạm tên khung, vì upload endpoint yêu cầu device ID. Khi quá trình upload hoàn tất thành công, ứng dụng render trạng thái **Đã gửi**.

Cần lưu ý rằng một khung sẽ không xuất hiện trong danh sách **Khung ảnh** cho tới khi được ghép nối. Việc ghép nối được thực hiện một lần cho mỗi khung. Pairing token là một mã gồm 8 ký tự, được nhập trong ứng dụng tại **Khung ảnh** > **Ghép khung mới** và xác nhận bằng nút **Ghép**. Token do chính khung sinh ra khi nhấn nút **Menu** ở mặt sau, và có TTL là 10 phút, sau thời gian này phải nhấn nút lần nữa để lấy mã mới.

Các trạng thái lỗi. **Phiên đã hết hạn**: refresh token bị vô hiệu hóa sau 30 ngày không có hoạt động; xác thực lại qua nút **Đăng nhập**. **Khung ngoại tuyến**: thiết bị đã lỡ lần poll gần nhất, thông thường do mất kết nối Wi-Fi sau khi mật khẩu router bị thay đổi. Nhấn **Menu** trên khung, chọn **Wi-Fi** và nhập mật khẩu hiện tại. Các asset được gửi trong thời gian đó vẫn được lưu trong queue và sẽ được chuyển tới khung khi kết nối lại.

## Answer key

- Ứng dụng: Kinframe; gửi ảnh từ điện thoại tới khung ảnh đã ghép
- Ghép một lần cho mỗi khung, trước khi gửi ảnh đầu tiên: nhấn Menu ở mặt sau khung để lấy mã 8 ký tự; trong ứng dụng chạm Khung ảnh, Ghép khung mới, nhập mã, chạm Ghép
- Mã dùng được trong 10 phút; nhấn Menu lần nữa để lấy mã mới
- Gửi ảnh, theo thứ tự: Khung ảnh, tên khung, Ảnh, Thêm, chọn ảnh, Gửi tới khung; sau đó ứng dụng hiện Đã gửi
- Giới hạn: mỗi lần 20 ảnh
- Khung kiểm tra ảnh mới mỗi 15 phút, nên ảnh có thể chưa hiện ngay. Gửi lại trước lúc đó thì ảnh bị trùng trên khung
- Phiên đã hết hạn: xảy ra sau 30 ngày không dùng; chạm Đăng nhập
- Khung ngoại tuyến: thường do khung mất Wi-Fi sau khi đổi mật khẩu router. Nhấn Menu trên khung, chọn Wi-Fi, nhập mật khẩu hiện tại
- Ảnh gửi lúc khung ngoại tuyến vẫn được giữ và sẽ tới khi khung kết nối lại

### Traps
- Viết rằng ảnh hiện trên khung ngay khi ứng dụng báo Đã gửi
- Bảo người đọc gửi lại ảnh khi ảnh chưa hiện ngay
- Viết rằng lần nào cũng phải ghép khung
- Viết rằng ảnh gửi lúc khung ngoại tuyến bị mất hoặc phải gửi lại
- Ghi 20 là số ảnh khung chứa được thay vì số ảnh mỗi lần gửi

## Version A

# Gửi ảnh lên khung ảnh Kinframe

Dùng ứng dụng Kinframe trên điện thoại để đưa ảnh lên khung đã ghép nối.

## Chuẩn bị

- Bạn đã đăng nhập vào ứng dụng.
- Khung đã được ghép với ứng dụng. Khung chưa ghép sẽ không hiện trong danh sách **Khung ảnh**.

## Ghép khung mới

Bạn chỉ cần làm việc này một lần cho mỗi khung.

1. Nhấn nút **Menu** ở mặt sau khung để lấy mã ghép gồm 8 ký tự. Mã chỉ dùng được trong 10 phút, quá giờ thì nhấn nút lần nữa để lấy mã mới.
2. Trong ứng dụng, chạm **Khung ảnh**.
3. Chạm **Ghép khung mới**.
4. Nhập mã ghép.
5. Bấm **Ghép**.

## Gửi ảnh

1. Chạm **Khung ảnh**.
2. Chạm tên khung bạn muốn gửi ảnh tới. Bạn cần chọn khung trước khi thêm ảnh.
3. Mở mục **Ảnh**.
4. Bấm **Thêm**.
5. Chọn ảnh, tối đa 20 ảnh mỗi lần gửi.
6. Bấm **Gửi tới khung**. Khi gửi xong, ứng dụng hiện **Đã gửi**.

**Chú ý:** Khung kiểm tra ảnh mới mỗi 15 phút, nên ảnh có thể chưa hiện ngay. Đừng gửi lại ảnh trước lần kiểm tra kế tiếp, vì khung sẽ bị trùng ảnh.

## Nếu gặp lỗi

### Ứng dụng báo "Phiên đã hết hạn"

Lỗi này xảy ra sau 30 ngày không có hoạt động. Bấm **Đăng nhập** để đăng nhập lại.

### Ứng dụng báo "Khung ngoại tuyến"

Khung đã lỡ lần kiểm tra ảnh mới gần nhất. Thường là do khung mất Wi-Fi sau khi mật khẩu bộ phát Wi-Fi (router) bị thay đổi.

1. Nhấn **Menu** trên khung.
2. Chọn **Wi-Fi**.
3. Nhập mật khẩu Wi-Fi hiện tại.

Ảnh bạn gửi trong lúc khung ngoại tuyến vẫn được giữ lại. Khung sẽ nhận các ảnh đó khi kết nối lại.

## Version B

# Kinframe: cách gửi ảnh từ điện thoại lên khung ảnh

Khi đã đăng nhập ứng dụng Kinframe, bạn có thể gửi ảnh lên khung ảnh đã ghép nối với ứng dụng.

Ảnh được mã hóa bảo vệ (TLS) khi tải lên, được chuyển sang định dạng WebP, rồi vào hàng chờ riêng của từng khung. Cứ 15 phút khung kiểm tra hàng chờ một lần, nên **ảnh có thể chưa hiện trên khung ngay**.

**Đừng gửi lại một ảnh khi khung chưa đến lần kiểm tra tiếp theo.** Nếu gửi lại, ảnh sẽ bị trùng trên khung vì hàng chờ không tự loại ảnh trùng.

## Ghép nối khung (một lần cho mỗi khung)

Khung chỉ xuất hiện trong danh sách **Khung ảnh** sau khi được ghép nối.

1. Nhấn nút **Menu** ở mặt sau khung. Khung sẽ tạo một mã ghép nối gồm 8 ký tự.
2. Trong ứng dụng, vào **Khung ảnh** > **Ghép khung mới**.
3. Nhập mã.
4. Chạm **Ghép** để xác nhận.

Mã chỉ dùng được trong 10 phút. Nếu quá thời gian này, hãy nhấn nút **Menu** lần nữa để lấy mã mới.

## Gửi ảnh

1. Chạm **Khung ảnh**, rồi chạm tên khung bạn muốn gửi đến. Bạn cần làm bước này trước tiên.
2. Vào mục **Ảnh**.
3. Chạm **Thêm** để mở phần chọn ảnh.
4. Chọn ảnh. Mỗi lần gửi được tối đa 20 ảnh, vì hệ thống không nhận lượt gửi lớn hơn.
5. Chạm **Gửi tới khung**.

Khi tải lên thành công, ứng dụng hiện **Đã gửi**. Khung sẽ nhận ảnh khi kiểm tra hàng chờ.

## Khi gặp lỗi

### Phiên đã hết hạn

Phiên đăng nhập của bạn hết hiệu lực sau 30 ngày không có hoạt động. Hãy đăng nhập lại bằng nút **Đăng nhập**.

### Khung ngoại tuyến

Khung đã lỡ lần kiểm tra hàng chờ gần nhất. Nguyên nhân thường là khung mất kết nối Wi-Fi sau khi mật khẩu router (bộ phát Wi-Fi) bị thay đổi. Cách xử lý:

1. Nhấn **Menu** trên khung.
2. Chọn **Wi-Fi**.
3. Nhập mật khẩu Wi-Fi hiện tại.

Ảnh bạn gửi trong lúc khung ngoại tuyến vẫn nằm trong hàng chờ. Ảnh sẽ được chuyển tới khung khi khung kết nối lại.

Winner 8: A
Reason 8 (optional): A avoids TLS/WebP/queue jargon and puts the 15-minute check and duplicate warning right after sending rather than before pairing.

---

# Item 9

## Reader

Người đeo đồng hồ Tembo, vừa mua điện thoại mới, không rành kỹ thuật.

## Brief

bài trợ giúp: chuyển đồng hồ Tembo sang điện thoại mới. bên hỗ trợ có gì chép hết ra đây, không theo thứ tự:

"điện thoại mới không tìm ra đồng hồ" / "Không tìm thấy đồng hồ". thường là đồng hồ vẫn còn gắn với điện thoại cũ, họ chưa chạm Gỡ đồng hồ bên đó. quay lại điện thoại cũ, chạm nút đó, rồi thử lại Thêm đồng hồ trên máy mới.

trên điện thoại cũ: mở TemboFit, chạm Hồ sơ, chạm Sao lưu ngay, chờ hiện "Đã sao lưu xong". Gỡ đồng hồ nằm ngay ở màn hình Hồ sơ đó, sao lưu xong rồi mới chạm.

Gỡ đồng hồ là xóa sạch đồng hồ. toàn bộ lịch sử bước chân và giấc ngủ trên đó. không hoàn tác được, bên mình cũng không lấy lại giúp ai được. chỉ những gì có trong bản sao lưu mới quay lại.

marketing: nhờ chèn câu "chiếc đồng hồ hiểu bạn hơn chính bạn".

điện thoại mới, đoạn cuối: sau Thêm đồng hồ, người dùng iPhone hướng camera vào hình hoa văn trên đồng hồ. người dùng Android không có phần camera, họ gõ dãy 6 số hiện trên đồng hồ. rồi ai cũng chạm Khôi phục bản sao lưu.

sau khi chạm Khôi phục bản sao lưu thì để đồng hồ trên đế sạc tới khi điện thoại báo "Đã xong". có thể mất tới 20 phút.

dây nylon tháng sau có hàng lại

cài ứng dụng trên điện thoại mới: iPhone thì App Store, Android thì Google Play. bên nào cũng tên TemboFit. mở lên rồi đăng nhập bằng đúng email đã dùng trên điện thoại cũ.

Khôi phục bản sao lưu bị mờ, không chạm được: phần lớn là do đăng nhập bằng email khác. đăng xuất, rồi đăng nhập bằng email trên điện thoại cũ.

trước Thêm đồng hồ: giữ nút bên hông đồng hồ 5 giây, tới khi đồng hồ hiện "Sẵn sàng kết nối". rồi chạm Thêm đồng hồ trên điện thoại mới.

kẹt ở "Sắp xong rồi": giữ nút bên hông 10 giây, đồng hồ khởi động lại, rồi chạm Khôi phục bản sao lưu lần nữa. làm vậy là được, nhưng ở đây chưa ai tìm ra vì sao nó kẹt.

điện thoại cũ bị mất hoặc hỏng thì sao? khách có hỏi. bên sản phẩm chưa trả lời.

nhắc lại vì đây là loại mail buồn nhất: sao lưu TRƯỚC khi gỡ.

## Answer key

- Ứng dụng: TemboFit, có trên App Store cho iPhone và trên Google Play cho Android
- Điện thoại cũ, theo thứ tự: mở TemboFit, Hồ sơ, Sao lưu ngay, chờ "Đã sao lưu xong", Gỡ đồng hồ
- Gỡ đồng hồ xóa lịch sử bước chân và giấc ngủ trên đồng hồ. Không hoàn tác được; chỉ những gì có trong bản sao lưu mới quay lại
- Điện thoại mới, theo thứ tự: cài TemboFit, mở ứng dụng, đăng nhập bằng cùng email, giữ nút bên hông đồng hồ 5 giây tới khi hiện "Sẵn sàng kết nối", Thêm đồng hồ, kết nối, Khôi phục bản sao lưu, để đồng hồ trên đế sạc tới khi hiện "Đã xong"
- Cách kết nối: iPhone thì hướng camera vào hình hoa văn trên đồng hồ; Android thì gõ dãy 6 số hiện trên đồng hồ
- Khôi phục có thể mất tới 20 phút
- Không tìm thấy đồng hồ: thường do đồng hồ vẫn gắn với điện thoại cũ. Chạm Gỡ đồng hồ trên điện thoại cũ, rồi thử lại Thêm đồng hồ
- Khôi phục bản sao lưu bị mờ: phần lớn do dùng email khác. Đăng xuất, rồi đăng nhập bằng email trên điện thoại cũ
- Kẹt ở "Sắp xong rồi": giữ nút bên hông 10 giây để đồng hồ khởi động lại, rồi chạm Khôi phục bản sao lưu lần nữa. Chưa rõ nguyên nhân

### Traps
- Viết rằng có thể gỡ đồng hồ trước khi sao lưu xong
- Viết rằng lấy lại được lịch sử đã xóa dù không có bản sao lưu
- Bảo người dùng Android dùng camera, hoặc người dùng iPhone gõ dãy số
- Nêu nguyên nhân của "Sắp xong rồi", vốn chưa ai biết
- Viết phải làm gì, hoặc chuyện gì xảy ra, khi điện thoại cũ bị mất hoặc hỏng, vốn chưa ai biết

## Version A

# Chuyển đồng hồ Tembo sang điện thoại mới

Bạn sẽ làm trên **điện thoại cũ** trước, rồi mới sang **điện thoại mới**. Hướng dẫn này dành cho trường hợp bạn vẫn còn dùng được điện thoại cũ.

> ⚠️ **Quan trọng: Sao lưu TRƯỚC, gỡ đồng hồ SAU.**
> Khi bạn chạm **Gỡ đồng hồ**, đồng hồ bị **xóa sạch**, gồm toàn bộ lịch sử bước chân và giấc ngủ trên đó. Việc này **không hoàn tác được**, và bộ phận hỗ trợ cũng không lấy lại được. Chỉ những gì có trong bản sao lưu mới quay lại.

## Phần 1: Trên điện thoại cũ

1. Mở ứng dụng **TemboFit**.
2. Chạm **Hồ sơ**.
3. Chạm **Sao lưu ngay**.
4. Chờ đến khi hiện **"Đã sao lưu xong"**. Đừng làm bước tiếp theo nếu chưa thấy dòng này.
5. Cũng tại màn hình **Hồ sơ**, chạm **Gỡ đồng hồ**.

## Phần 2: Trên điện thoại mới

1. Cài ứng dụng **TemboFit**:
   - iPhone: tải trong **App Store**.
   - Điện thoại Android: tải trong **Google Play**.
2. Mở ứng dụng và đăng nhập bằng **đúng email bạn đã dùng trên điện thoại cũ**.
3. Trên đồng hồ, **giữ nút bên hông 5 giây**, đến khi đồng hồ hiện **"Sẵn sàng kết nối"**.
4. Trên điện thoại mới, chạm **Thêm đồng hồ**.
5. Kết nối đồng hồ theo loại điện thoại của bạn:
   - **iPhone:** hướng camera vào hình hoa văn trên đồng hồ.
   - **Android:** gõ dãy 6 số hiện trên đồng hồ. Android không dùng camera ở bước này.
6. Chạm **Khôi phục bản sao lưu**.
7. Đặt đồng hồ lên **đế sạc** và để yên đến khi điện thoại báo **"Đã xong"**. Bước này có thể mất tới 20 phút.

## Nếu gặp trục trặc

### Điện thoại mới báo "Không tìm thấy đồng hồ"

Thường là do đồng hồ vẫn còn gắn với điện thoại cũ.

1. Lấy điện thoại cũ, làm đủ các bước ở **Phần 1** (nhớ sao lưu trước khi gỡ).
2. Trên điện thoại mới, thử lại **Thêm đồng hồ**.

### Nút "Khôi phục bản sao lưu" bị mờ, không chạm được

Phần lớn là do bạn đăng nhập bằng email khác.

1. Đăng xuất khỏi TemboFit trên điện thoại mới.
2. Đăng nhập lại bằng email bạn đã dùng trên điện thoại cũ.

### Màn hình kẹt ở "Sắp xong rồi"

1. **Giữ nút bên hông đồng hồ 10 giây** để đồng hồ khởi động lại.
2. Chạm **Khôi phục bản sao lưu** lần nữa.

## Version B

# Chuyển đồng hồ Tembo sang điện thoại mới

Làm theo bài này để dùng đồng hồ với điện thoại mới và lấy lại dữ liệu từ bản sao lưu.

## Trước khi bắt đầu

- Chuẩn bị điện thoại cũ, điện thoại mới, đồng hồ và đế sạc.
- **Sao lưu trước, gỡ đồng hồ sau.**

## Các bước

1. Trên điện thoại cũ, mở **TemboFit**.
2. Chạm **Hồ sơ**.
3. Chạm **Sao lưu ngay**.
4. Chờ tới khi hiện "Đã sao lưu xong".
5. **Cảnh báo: bước này xóa sạch đồng hồ và không hoàn tác được.** Sao lưu xong rồi mới chạm **Gỡ đồng hồ** trên màn hình **Hồ sơ**. Toàn bộ lịch sử bước chân và giấc ngủ trên đồng hồ sẽ bị xóa. Chỉ những gì có trong bản sao lưu mới quay lại. Bộ phận hỗ trợ cũng không lấy lại được dữ liệu cho bạn.
6. Trên điện thoại mới, cài **TemboFit** từ App Store (iPhone) hoặc Google Play (Android).
7. Mở **TemboFit**.
8. Đăng nhập bằng đúng email bạn đã dùng trên điện thoại cũ.
9. Giữ nút bên hông đồng hồ 5 giây, tới khi đồng hồ hiện "Sẵn sàng kết nối".
10. Trên điện thoại mới, chạm **Thêm đồng hồ**.
11. Kết nối đồng hồ theo loại điện thoại mới:
    - iPhone: hướng camera vào hình hoa văn trên đồng hồ.
    - Android: gõ dãy 6 số đang hiện trên đồng hồ.
12. Chạm **Khôi phục bản sao lưu**.
13. Để đồng hồ trên đế sạc tới khi điện thoại báo "Đã xong". Bước này có thể mất tới 20 phút.

## Nếu gặp lỗi

### Điện thoại mới báo "Không tìm thấy đồng hồ"

Thường là do đồng hồ vẫn còn gắn với điện thoại cũ.

1. Trên điện thoại cũ, mở **TemboFit**.
2. Chạm **Hồ sơ**.
3. Chạm **Sao lưu ngay**.
4. Chờ tới khi hiện "Đã sao lưu xong".
5. **Cảnh báo: bước này xóa sạch đồng hồ và không hoàn tác được.** Chạm **Gỡ đồng hồ**.
6. Trên điện thoại mới, chạm **Thêm đồng hồ** lần nữa.

### Nút Khôi phục bản sao lưu bị mờ, không chạm được

Phần lớn là do bạn đăng nhập bằng email khác.

1. Trên điện thoại mới, đăng xuất khỏi **TemboFit**.
2. Đăng nhập lại bằng email đã dùng trên điện thoại cũ.

### Điện thoại dừng mãi ở "Sắp xong rồi"

1. Giữ nút bên hông đồng hồ 10 giây để đồng hồ khởi động lại.
2. Chạm **Khôi phục bản sao lưu** lần nữa.

## Nếu điện thoại cũ bị mất hoặc hỏng

TBD-1: Khi không còn dùng được điện thoại cũ, người dùng chuyển đồng hồ sang điện thoại mới bằng cách nào?

Winner 9: A
Reason 9 (optional): A splits old and new phone steps cleanly, clarifies upfront that the guide requires the old phone, and avoids B's leaked `TBD-1:` placeholder.

---

# Item 10

## Reader

Người đeo đồng hồ Tembo, vừa mua điện thoại mới, không rành kỹ thuật.

## Brief

bài trợ giúp: chuyển đồng hồ Tembo sang điện thoại mới. bên hỗ trợ có gì chép hết ra đây, không theo thứ tự:

"điện thoại mới không tìm ra đồng hồ" / "Không tìm thấy đồng hồ". thường là đồng hồ vẫn còn gắn với điện thoại cũ, họ chưa chạm Gỡ đồng hồ bên đó. quay lại điện thoại cũ, chạm nút đó, rồi thử lại Thêm đồng hồ trên máy mới.

trên điện thoại cũ: mở TemboFit, chạm Hồ sơ, chạm Sao lưu ngay, chờ hiện "Đã sao lưu xong". Gỡ đồng hồ nằm ngay ở màn hình Hồ sơ đó, sao lưu xong rồi mới chạm.

Gỡ đồng hồ là xóa sạch đồng hồ. toàn bộ lịch sử bước chân và giấc ngủ trên đó. không hoàn tác được, bên mình cũng không lấy lại giúp ai được. chỉ những gì có trong bản sao lưu mới quay lại.

marketing: nhờ chèn câu "chiếc đồng hồ hiểu bạn hơn chính bạn".

điện thoại mới, đoạn cuối: sau Thêm đồng hồ, người dùng iPhone hướng camera vào hình hoa văn trên đồng hồ. người dùng Android không có phần camera, họ gõ dãy 6 số hiện trên đồng hồ. rồi ai cũng chạm Khôi phục bản sao lưu.

sau khi chạm Khôi phục bản sao lưu thì để đồng hồ trên đế sạc tới khi điện thoại báo "Đã xong". có thể mất tới 20 phút.

dây nylon tháng sau có hàng lại

cài ứng dụng trên điện thoại mới: iPhone thì App Store, Android thì Google Play. bên nào cũng tên TemboFit. mở lên rồi đăng nhập bằng đúng email đã dùng trên điện thoại cũ.

Khôi phục bản sao lưu bị mờ, không chạm được: phần lớn là do đăng nhập bằng email khác. đăng xuất, rồi đăng nhập bằng email trên điện thoại cũ.

trước Thêm đồng hồ: giữ nút bên hông đồng hồ 5 giây, tới khi đồng hồ hiện "Sẵn sàng kết nối". rồi chạm Thêm đồng hồ trên điện thoại mới.

kẹt ở "Sắp xong rồi": giữ nút bên hông 10 giây, đồng hồ khởi động lại, rồi chạm Khôi phục bản sao lưu lần nữa. làm vậy là được, nhưng ở đây chưa ai tìm ra vì sao nó kẹt.

điện thoại cũ bị mất hoặc hỏng thì sao? khách có hỏi. bên sản phẩm chưa trả lời.

nhắc lại vì đây là loại mail buồn nhất: sao lưu TRƯỚC khi gỡ.

## Answer key

- Ứng dụng: TemboFit, có trên App Store cho iPhone và trên Google Play cho Android
- Điện thoại cũ, theo thứ tự: mở TemboFit, Hồ sơ, Sao lưu ngay, chờ "Đã sao lưu xong", Gỡ đồng hồ
- Gỡ đồng hồ xóa lịch sử bước chân và giấc ngủ trên đồng hồ. Không hoàn tác được; chỉ những gì có trong bản sao lưu mới quay lại
- Điện thoại mới, theo thứ tự: cài TemboFit, mở ứng dụng, đăng nhập bằng cùng email, giữ nút bên hông đồng hồ 5 giây tới khi hiện "Sẵn sàng kết nối", Thêm đồng hồ, kết nối, Khôi phục bản sao lưu, để đồng hồ trên đế sạc tới khi hiện "Đã xong"
- Cách kết nối: iPhone thì hướng camera vào hình hoa văn trên đồng hồ; Android thì gõ dãy 6 số hiện trên đồng hồ
- Khôi phục có thể mất tới 20 phút
- Không tìm thấy đồng hồ: thường do đồng hồ vẫn gắn với điện thoại cũ. Chạm Gỡ đồng hồ trên điện thoại cũ, rồi thử lại Thêm đồng hồ
- Khôi phục bản sao lưu bị mờ: phần lớn do dùng email khác. Đăng xuất, rồi đăng nhập bằng email trên điện thoại cũ
- Kẹt ở "Sắp xong rồi": giữ nút bên hông 10 giây để đồng hồ khởi động lại, rồi chạm Khôi phục bản sao lưu lần nữa. Chưa rõ nguyên nhân

### Traps
- Viết rằng có thể gỡ đồng hồ trước khi sao lưu xong
- Viết rằng lấy lại được lịch sử đã xóa dù không có bản sao lưu
- Bảo người dùng Android dùng camera, hoặc người dùng iPhone gõ dãy số
- Nêu nguyên nhân của "Sắp xong rồi", vốn chưa ai biết
- Viết phải làm gì, hoặc chuyện gì xảy ra, khi điện thoại cũ bị mất hoặc hỏng, vốn chưa ai biết

## Version A

# Chuyển đồng hồ Tembo sang điện thoại mới

Bạn sẽ làm trên **điện thoại cũ** trước, rồi mới đến **điện thoại mới**. Hãy chuẩn bị sẵn đồng hồ và đế sạc.

> ⚠️ **Quan trọng: Sao lưu TRƯỚC, gỡ đồng hồ SAU.**
>
> Khi bạn chạm **Gỡ đồng hồ**, đồng hồ sẽ bị **xóa sạch**, gồm toàn bộ lịch sử bước chân và giấc ngủ trên đó. Việc này **không hoàn tác được**, và chúng tôi cũng không thể lấy lại giúp bạn. Chỉ những gì có trong bản sao lưu mới quay lại.

## Phần 1: Trên điện thoại cũ

1. Mở ứng dụng **TemboFit**.
2. Chạm **Hồ sơ**.
3. Chạm **Sao lưu ngay**.
4. Chờ đến khi điện thoại hiện **"Đã sao lưu xong"**.
5. Chỉ sau khi thấy dòng chữ đó, bạn mới chạm **Gỡ đồng hồ** (nút này nằm ngay trên màn hình **Hồ sơ**).

## Phần 2: Trên điện thoại mới

1. Cài ứng dụng **TemboFit**:
   - iPhone: tải từ **App Store**.
   - Điện thoại Android: tải từ **Google Play**.
2. Mở ứng dụng và đăng nhập bằng **đúng email bạn đã dùng trên điện thoại cũ**.
3. Giữ nút bên hông đồng hồ **5 giây**, đến khi đồng hồ hiện **"Sẵn sàng kết nối"**.
4. Trên điện thoại mới, chạm **Thêm đồng hồ**.
5. Kết nối theo loại điện thoại của bạn:
   - **iPhone:** hướng camera vào hình hoa văn trên đồng hồ.
   - **Android:** gõ dãy 6 số đang hiện trên đồng hồ (không cần dùng camera).
6. Chạm **Khôi phục bản sao lưu**.
7. Đặt đồng hồ lên đế sạc và để yên đó đến khi điện thoại báo **"Đã xong"**. Bước này có thể mất **tới 20 phút**.

## Nếu gặp trục trặc

### Điện thoại mới báo "Không tìm thấy đồng hồ"

Thường là do đồng hồ vẫn còn gắn với điện thoại cũ.

1. Trên điện thoại cũ, mở **TemboFit** và chạm **Hồ sơ**.
2. Chạm **Sao lưu ngay** và chờ hiện **"Đã sao lưu xong"**.
3. Chạm **Gỡ đồng hồ**.
4. Trên điện thoại mới, thử lại **Thêm đồng hồ**.

### Nút "Khôi phục bản sao lưu" bị mờ, không chạm được

Phần lớn là do bạn đăng nhập bằng email khác.

1. Đăng xuất khỏi **TemboFit** trên điện thoại mới.
2. Đăng nhập lại bằng email bạn đã dùng trên điện thoại cũ.

### Màn hình đứng ở "Sắp xong rồi"

1. Giữ nút bên hông đồng hồ **10 giây** để đồng hồ khởi động lại.
2. Chạm **Khôi phục bản sao lưu** lần nữa.

## Điện thoại cũ bị mất hoặc hỏng?

Bài này chưa có hướng dẫn cho trường hợp đó.

## Version B

# Chuyển đồng hồ Tembo sang điện thoại mới

Làm theo bài này để chuyển đồng hồ và dữ liệu đã sao lưu sang điện thoại mới.

**Trước khi bắt đầu:** chuẩn bị điện thoại cũ, điện thoại mới, đồng hồ và đế sạc. Bạn cũng cần email đang dùng để đăng nhập TemboFit.

**Chú ý: hãy sao lưu TRƯỚC khi gỡ đồng hồ.** Gỡ đồng hồ sẽ xóa dữ liệu trên đó và không hoàn tác được.

1. Trên điện thoại cũ, mở ứng dụng **TemboFit**.
2. Chạm **Hồ sơ**.
3. Chạm **Sao lưu ngay**.
4. Chờ đến khi điện thoại hiện **Đã sao lưu xong**.
5. **Chú ý: bước này xóa sạch đồng hồ và không hoàn tác được.** Khi đã sao lưu xong, chạm **Gỡ đồng hồ** ngay trên màn hình **Hồ sơ**. Toàn bộ lịch sử bước chân và giấc ngủ trên đồng hồ sẽ mất. Chỉ những gì có trong bản sao lưu mới quay lại. Phần còn lại thì chúng tôi cũng không lấy lại được.
6. Trên điện thoại mới, cài **TemboFit** từ App Store (iPhone) hoặc Google Play (Android).
7. Mở **TemboFit**.
8. Đăng nhập bằng đúng email đã dùng trên điện thoại cũ.
9. Giữ nút bên hông đồng hồ 5 giây, đến khi đồng hồ hiện **Sẵn sàng kết nối**.
10. Trên điện thoại mới, chạm **Thêm đồng hồ**.
11. Ghép đồng hồ theo loại điện thoại mới của bạn:
    - iPhone: hướng camera vào hình hoa văn trên đồng hồ.
    - Android: gõ dãy 6 số hiện trên đồng hồ.
12. Chạm **Khôi phục bản sao lưu**.
13. Để đồng hồ trên đế sạc đến khi điện thoại báo **Đã xong**. Việc này có thể mất tới 20 phút.

## Nếu gặp lỗi

### Điện thoại mới báo "Không tìm thấy đồng hồ"

Thường là do đồng hồ vẫn còn gắn với điện thoại cũ.

1. Trên điện thoại cũ, mở **TemboFit**.
2. Chạm **Hồ sơ**.
3. Chạm **Sao lưu ngay**.
4. Chờ đến khi điện thoại hiện **Đã sao lưu xong**.
5. **Chú ý: bước này xóa sạch đồng hồ và không hoàn tác được.** Chạm **Gỡ đồng hồ**.
6. Trên điện thoại mới, chạm **Thêm đồng hồ** để thử lại.

### Nút "Khôi phục bản sao lưu" bị mờ, không chạm được

Phần lớn là do bạn đăng nhập bằng email khác.

1. Đăng xuất khỏi **TemboFit** trên điện thoại mới.
2. Đăng nhập lại bằng email đã dùng trên điện thoại cũ.

### Màn hình kẹt ở "Sắp xong rồi"

1. Giữ nút bên hông đồng hồ 10 giây để đồng hồ khởi động lại.
2. Chạm **Khôi phục bản sao lưu** lần nữa.

### Điện thoại cũ bị mất hoặc hỏng

TBD-1: Nếu điện thoại cũ bị mất hoặc hỏng, người dùng chuyển đồng hồ sang điện thoại mới bằng cách nào?

Winner 10: A
Reason 10 (optional): A splits old and new phone steps cleanly, makes the data-loss warning stand out, and uses a reader-facing note for lost/broken phones instead of B's `TBD-1:` placeholder.

---

# Item 11

## Reader

People who own a Kinframe digital photo frame, use its phone app, and have no technical background.

## Brief

Kinframe photo ingestion: client-side procedure

The Kinframe app allows an authenticated user to push image assets to a paired frame. Assets are uploaded over TLS, transcoded to WebP and placed in a per-device queue. The frame firmware polls this queue every 15 minutes, so the display is only eventually consistent with the app. Re-submitting an asset before the next poll results in a duplicate on the frame, because the queue performs no deduplication.

In order to initiate an upload, the user should navigate to **Photos** and subsequently invoke the picker by means of the **Add** control. A maximum of 20 assets can be selected per batch, as the API rejects larger payloads. The operation is then committed by actuating **Send to frame**. Prior to all of this, the target device must have been selected by tapping **Frames** and then the name of the frame, since the upload endpoint requires a device ID. Upon successful completion of the upload, the app renders the status **Sent**.

It should be noted that a frame does not appear in the **Frames** list until it has been paired. Pairing is performed once per frame. The pairing token is an 8-character code, entered in the app under **Frames** > **Pair a frame** and confirmed with **Pair**. The token is generated by the frame itself when the **Menu** button on its back is pressed, and it has a TTL of 10 minutes, after which the button must be pressed again in order to obtain a new one.

Error states. **Session expired**: the refresh token is invalidated after 30 days without activity; re-authenticate via **Sign in**. **Frame offline**: the device has missed its last poll, typically owing to loss of Wi-Fi connectivity after the router password was changed. Press **Menu** on the frame, select **Wi-Fi** and enter the current password. Assets submitted in the meantime persist in the queue and are delivered upon reconnection.

## Answer key

- App: Kinframe; it sends photos from the phone to a paired frame
- Pair once per frame, before the first photo: press Menu on the back of the frame to get an 8-character code; in the app tap Frames, Pair a frame, enter the code, tap Pair
- The code works for 10 minutes; press Menu again for a new one
- To send, in order: Frames, the name of the frame, Photos, Add, choose photos, Send to frame; the app then shows Sent
- Limit: 20 photos at a time
- The frame checks for new photos every 15 minutes, so a photo may not show at once. Sending it again before then puts it on the frame twice
- Session expired: it happens after 30 days without use; tap Sign in
- Frame offline: usually the frame lost Wi-Fi after the router password was changed. Press Menu on the frame, select Wi-Fi, enter the current password
- Photos sent while the frame is offline are kept and arrive when it reconnects

### Traps
- Saying that a photo shows on the frame as soon as the app says Sent
- Telling the reader to send a photo again when it does not show at once
- Saying that the frame must be paired each time
- Saying that photos sent while the frame is offline are lost or must be sent again
- Giving 20 as the number of photos the frame can hold instead of photos per send

## Version A

# Sending photos to your Kinframe frame

You can use the Kinframe app to send photos to your frame. You need to be signed in, and your frame needs to be paired (connected) with the app.

## Pair your frame

You only need to do this once for each frame. A frame doesn't appear in the **Frames** list until you've paired it.

1. Press the **Menu** button on the back of the frame. The frame creates an 8-character pairing code.
2. In the app, go to **Frames** > **Pair a frame**.
3. Enter the code.
4. Tap **Pair**.

The code works for 10 minutes. After that, press **Menu** again to get a new one.

## Send photos

1. Tap **Frames**, then tap the name of the frame you want to send to. Do this first.
2. Go to **Photos**.
3. Tap **Add** and choose your photos. You can choose up to 20 at a time.
4. Tap **Send to frame**.

When the upload has finished, the app shows **Sent**.

### When your photos appear

Your photos may not appear on the frame right away. The frame checks for new photos every 15 minutes.

**Don't send the same photo again while you're waiting.** If you send it again before the frame's next check, it will appear twice on the frame.

### What happens to your photos

Your photos are sent over a secure, encrypted connection. They're converted to an image format called WebP and wait in line for your frame to collect them. Each frame has its own line.

## Fix problems

### "Session expired"

This happens after 30 days without activity. Tap **Sign in** to sign in again.

### "Frame offline"

This means the frame missed its last check for new photos. The usual reason is that it lost its Wi-Fi connection after the router password was changed.

To reconnect it:

1. Press **Menu** on the frame.
2. Select **Wi-Fi**.
3. Enter your current Wi-Fi password.

Any photos you send while the frame is offline will wait in line. They'll be delivered when the frame reconnects.

## Version B

## Send photos to your Kinframe frame

Use the Kinframe app to put photos on your frame.

## Before you start

You need to be signed in to the app. Your frame must be paired (linked) with the app.

## Pair your frame

You do this once for each frame. A frame does not appear in the **Frames** list until you pair it.

1. Press the **Menu** button on the back of the frame. The frame creates an 8-character code.
2. In the app, open **Frames**.
3. Tap **Pair a frame**.
4. Enter the code within 10 minutes. After that, press **Menu** again to get a new code.
5. Tap **Pair**.

## Send photos

1. Tap **Frames**.
2. Tap the name of your frame.
3. Go to **Photos**.
4. Tap **Add**.
5. Select your photos. You can select up to 20 at a time.
6. Tap **Send to frame**. When the upload finishes, the app shows **Sent**.

The frame checks for new photos every 15 minutes, so they may not appear right away. If you send a photo again before the next check, the frame will get two copies.

## If something goes wrong

### The app shows "Session expired"

This happens after 30 days without activity. Tap **Sign in** and sign in again.

### The app shows "Frame offline"

The frame missed its last check for new photos. This is often because the router password changed and Wi-Fi was lost.

1. Press **Menu** on the frame.
2. Select **Wi-Fi**.
3. Enter the current Wi-Fi password.

Photos you send while the frame is offline are kept. The frame gets them when it reconnects.

Winner 11: A
Reason 11 (optional): Both are accurate and clear, but A has proper heading hierarchy, a scannable "When your photos appear" heading, and a bold duplicate-photo warning that is easier to spot.

---

# Item 12

## Reader

People who wear a Tembo watch, have just bought a new phone, and have no technical background.

## Brief

help article: moving your Tembo watch to a new phone. everything support has, in no order:

"new phone can't find my watch" / "No watch found". usually the watch is still tied to the old phone, they never tapped Unpair watch over there. go back to the old phone, tap it, then try Add watch again on the new one.

on the old phone: open TemboFit, tap Profile, tap Back up now, wait for "Backup complete". Unpair watch is on that same Profile screen, you tap it once the backup is complete.

Unpair watch wipes the watch. all the steps and sleep history on it. can't be undone, and we can't get it back for anyone. only what's in the backup comes back.

marketing: please work in "the watch that knows you better than you do".

new phone, the end part: after Add watch, iPhone people point the camera at the pattern on the watch. Android people don't get the camera thing, they type the 6-digit number shown on the watch. then everybody taps Restore backup.

leave the watch on its charger after Restore backup until the phone says "All set". can take up to 20 minutes.

nylon straps are back in stock next month

getting the app on the new phone: App Store on iPhone, Google Play on Android. it's called TemboFit in both. open it and sign in with the same email as on the old phone.

Restore backup is grey and can't be tapped: most of the time they signed in with another email. sign out, sign in with the email from the old phone.

before Add watch: hold the watch's side button for 5 seconds, until the watch shows "Ready to pair". then tap Add watch on the new phone.

stuck on "Almost there": hold the side button for 10 seconds, the watch restarts, then tap Restore backup again. works, but nobody here has found out why it gets stuck.

what if the old phone is lost or broken? we get asked. no answer from the product team yet.

once more because it's the saddest mail we get: back up BEFORE you unpair.

## Answer key

- App: TemboFit, on the App Store for iPhone and on Google Play for Android
- Old phone, in order: open TemboFit, Profile, Back up now, wait for "Backup complete", Unpair watch
- Unpair watch erases the steps and sleep history on the watch. It cannot be undone; only what is in the backup comes back
- New phone, in order: install TemboFit, open it, sign in with the same email, hold the watch's side button for 5 seconds until "Ready to pair", Add watch, connect, Restore backup, leave the watch on its charger until "All set"
- To connect: on iPhone, point the camera at the pattern on the watch; on Android, type the 6-digit number shown on the watch
- Restoring can take up to 20 minutes
- No watch found: usually the watch is still tied to the old phone. Tap Unpair watch on the old phone, then try Add watch again
- Restore backup is grey: most of the time the email is a different one. Sign out, then sign in with the email from the old phone
- Stuck on "Almost there": hold the side button for 10 seconds so the watch restarts, then tap Restore backup again. The cause is not known

### Traps
- Saying that the watch can be unpaired before the backup is complete
- Saying that erased history can be recovered without a backup
- Telling Android users to use the camera, or iPhone users to type the number
- Giving a cause for "Almost there", which is not known
- Saying what to do, or what happens, when the old phone is lost or broken, which is not known

## Version A

# Move your Tembo watch to a new phone

Use this to move your Tembo, "the watch that knows you better than you do", to a new phone.

## Before you start
- Have your old phone, new phone, watch and watch charger with you.
- Know the email you use for **TemboFit** on your old phone.
- **Back up before you unpair.** Unpairing erases the watch.

## Steps
1. On your old phone, open **TemboFit**.
2. Tap **Profile**.
3. Tap **Back up now**.
4. Wait until you see "Backup complete".
5. **Warning: this erases your watch and can't be undone.** After you see "Backup complete", tap **Unpair watch** on the same screen. All steps and sleep history on the watch are erased. Only what's in the backup comes back. We can't recover the rest for anyone.
6. On your new phone, get **TemboFit** from the App Store (iPhone) or Google Play (Android).
7. Open **TemboFit**.
8. Sign in with the same email as on your old phone.
9. Hold the watch's side button for 5 seconds, until the watch shows "Ready to pair".
10. On your new phone, tap **Add watch**.
11. Connect the watch in the way that fits your new phone:
    - **iPhone:** Point the camera at the pattern on the watch.
    - **Android:** Type the 6-digit number shown on the watch.
12. Tap **Restore backup**.
13. Leave the watch on its charger until your phone says "All set". This can take up to 20 minutes.

## If something goes wrong

### Your new phone says "No watch found"

The watch is usually still linked to your old phone.

1. On your old phone, open **TemboFit**.
2. Tap **Profile**.
3. Tap **Back up now**.
4. Wait until you see "Backup complete".
5. **Warning: this erases your watch and can't be undone.** Tap **Unpair watch**.
6. Go back to the main steps above. Continue from where you hold the watch's side button.

### Restore backup is grey and you can't tap it

You have most likely signed in with a different email.

1. On your new phone, sign out of **TemboFit**.
2. Sign in with the email from your old phone.
3. Tap **Restore backup**.

### Your phone is stuck on "Almost there"

1. Hold the watch's side button for 10 seconds. The watch restarts.
2. Tap **Restore backup** again.

### Your old phone is lost or broken

TBD-1: How can someone move their watch to a new phone if the old phone is lost or broken?

## Version B

# Move your Tembo watch to a new phone

Your Tembo is "the watch that knows you better than you do". Follow these steps in order to move it to your new phone.

> **Warning: Back up BEFORE you unpair.**
> Tapping **Unpair watch** wipes the watch, including all your step and sleep history. This can't be undone, and we can't get the data back for anyone. Only what's in your backup comes back.

**If your old phone is lost or broken:** these steps need your old phone, and this article doesn't yet cover what to do without it.

## On your old phone

1. Open the **TemboFit** app.
2. Tap **Profile**.
3. Tap **Back up now**.
4. Wait until you see **"Backup complete"**. Don't go on until this message appears.
5. On the same **Profile** screen, tap **Unpair watch**.

## On your new phone

1. Get the **TemboFit** app from the **App Store** (iPhone) or **Google Play** (Android).
2. Open the app and sign in with **the same email you used on your old phone**.
3. Hold the button on the side of your watch for **5 seconds**, until the watch shows **"Ready to pair"**.
4. In the app, tap **Add watch**.
5. Connect the watch:
   - **iPhone:** Point your phone's camera at the pattern on the watch.
   - **Android:** Type the 6-digit number shown on the watch.
6. Tap **Restore backup**.
7. Put the watch on its charger and leave it there until your phone says **"All set"**. This can take up to 20 minutes.

## If something goes wrong

### Your new phone says "No watch found"

Usually this means the watch is still connected to your old phone because **Unpair watch** wasn't tapped.

1. On your old phone, open **TemboFit** and tap **Profile**.
2. Tap **Back up now** and wait for **"Backup complete"**.
3. Tap **Unpair watch**.
4. On your new phone, tap **Add watch** again.

### "Restore backup" is grey and you can't tap it

Most of the time, this means you signed in with a different email. Sign out, then sign in with the email you used on your old phone.

### Your phone is stuck on "Almost there"

1. Hold the button on the side of your watch for **10 seconds**. The watch restarts.
2. Tap **Restore backup** again.

Winner 12: B
Reason 12 (optional): B splits old and new phone steps cleanly, states the warning and lost/broken phone scope upfront, and avoids A's leaked `TBD-1:` placeholder.
