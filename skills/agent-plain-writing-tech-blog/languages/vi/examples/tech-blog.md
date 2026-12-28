# Ví dụ tiếng Việt: tech-blog

Mẫu riêng cho tiếng Việt. Cấu trúc nằm trong phần loại văn bản của `SKILL.md`, ngưỡng nằm trong `profile.json`.

## Cặp xấu → tốt

Ví dụ minh họa. Chi tiết trong câu chuyện là bịa để làm mẫu. Khi viết thật, dùng chuyện của tác giả.

### 1. Mở bài

**Bad:** Trong thế giới công nghệ phát triển không ngừng như hiện nay, việc quản lý trạng thái trong ứng dụng React đóng vai trò vô cùng quan trọng. Hãy cùng tìm hiểu nhé!
**Good:** Tuần trước, một nút bấm trong app React của tôi cập nhật chậm hai giây. Nguyên nhân: tôi nhét mọi thứ vào một state toàn cục.

### 2. Giải thích khái niệm

**Bad:** Cache là một cơ chế lưu trữ tạm thời nhằm mục đích tăng tốc độ truy xuất dữ liệu bằng cách lưu giữ các bản sao của dữ liệu thường xuyên được truy cập.
**Good:** Cache là bản sao lưu sẵn của dữ liệu hay dùng. Lần sau cần, hệ thống lấy bản sao, không phải tính lại.

### 3. Ý kiến cá nhân

**Bad:** Có thể nói rằng việc sử dụng TypeScript mang lại nhiều lợi ích đáng kể trong quá trình phát triển phần mềm.
**Good:** Từ khi chuyển sang TypeScript, trình soạn thảo báo lỗi kiểu dữ liệu ngay lúc tôi gõ. Tôi không còn đợi đến lúc chạy mới biết.

### 4. Điều rút ra

**Bad:** Qua trải nghiệm này, chúng ta có thể rút ra nhiều bài học quý giá về tầm quan trọng của việc lập kế hoạch.
**Good:** Tôi mất cả buổi chiều chỉ vì lao vào code mà không viết plan 10 phút trước. Từ hôm đó, tôi không bỏ qua bước này nữa.

### 5. Chuyển mục

**Bad:** Bên cạnh đó, một vấn đề khác cũng cần được lưu ý là việc xử lý lỗi.
**Good:** (dùng tiêu đề mục) `## Lỗi thứ hai: không xử lý lỗi`

### 6. Tính từ thành chi tiết

**Bad:** Giao diện mới rất đẹp, hiện đại và thân thiện với người dùng.
**Good:** Giao diện mới mỗi màn hình chỉ có một nút chính. Người dùng không phải đoán bấm gì.

### 7. Câu nhồi ý

**Bad:** Công cụ này, vốn được phát triển nhằm hỗ trợ lập trình viên trong việc quản lý các phiên làm việc với AI, cho phép lưu lại lịch sử và đồng thời giúp chuyển giao giữa các agent một cách liền mạch.
**Good:** Công cụ này giúp tôi quản lý phiên làm việc với AI. Nó lưu lại lịch sử. Agent này làm tiếp được việc của agent khác.

### 8. Lời khuyên chung chung

**Bad:** Chúng ta nên luôn luôn chú ý đến chất lượng mã nguồn để đảm bảo tính bền vững lâu dài của dự án.
**Good:** Đặt một quy tắc: không merge nếu test đỏ. Quy tắc này cứu tôi ba lần trong tháng qua.

### 9. Thừa nhận giới hạn

**Bad:** Giải pháp này tuy có thể còn một số hạn chế nhất định nhưng nhìn chung vẫn mang lại hiệu quả tương đối tốt.
**Good:** Giải pháp này chưa xử lý được trường hợp mất mạng giữa chừng. Tôi chưa tìm ra cách gọn hơn.

### 10. Cắt mất câu nêu nguyên nhân

(Brief: timeout tăng từ 30 lên 120 giây, hàng đợi vẫn nghẽn, mỗi batch vẫn đọc 50.000 bản ghi.)

**Bad:** Tăng timeout không làm hết nghẽn.
**Good:** Tăng timeout không làm hết nghẽn. Mỗi batch vẫn đọc 50.000 bản ghi, nên chờ lâu hơn chỉ cho lần đọc chậm đó thêm thời gian.
**Fault:** Câu kết luận đứng một mình. Người đọc không thấy vì sao thay đổi không có tác dụng.
**Fix:** Giữ câu nối nguyên nhân, thay đổi và kết quả.

### 11. Tiêu đề khẩu hiệu

**Bad:** `## Cái giá ẩn của sự tiện lợi`
**Good:** `## Vì sao state dùng chung làm chậm biểu mẫu`

## Bài mẫu hoàn chỉnh

````markdown
# Một React context dùng chung làm biểu mẫu cài đặt chậm 1.800 ms

Gõ một chữ vào biểu mẫu cài đặt của chúng tôi, phải 1.800 ms sau chữ mới hiện ra. Cả 40 ô nhập cùng đọc một React context, nên mỗi lần gõ phím là tất cả render lại, kèm theo khung xem trước. Tôi chuyển state về từng biểu mẫu, và giờ cùng thao tác đó mất 12 ms.

## Vì sao trang thành ra như vậy

Lúc đầu trang chỉ có 4 ô. Tôi để chúng trong một context vì ngại truyền props qua ba tầng component. Thấy tiện, nên có thêm cài đặt nào chúng tôi cũng bỏ vào đó. Hai tháng sau, trang có 40 ô nhập, ba bảng chọn ngày và khung xem trước.

Không ai trong nhóm thấy chậm, vì tài khoản test gần như không có gì để xem trước. Một bạn QA mở bản sao của một tài khoản thật, gõ thử cái tên rồi gửi cho chúng tôi video quay màn hình.

## Phần kiểm tra tên không hề chậm

Tôi nghi server trước. Tuần trước đó, chúng tôi vừa thêm một bước kiểm tra, mỗi lần tên thay đổi lại gửi một request, nên request chậm có vẻ là câu trả lời hiển nhiên. Nhưng trong tab Network, request nào cũng về dưới 80 ms. Tôi tắt hẳn bước kiểm tra cho chắc, và chữ vẫn mất 1.800 ms mới hiện. Tôi đã mất hai tiếng cho hướng này.

## Vì sao `React.memo` không giúp được

Sau đó tôi mới mở Profiler của React DevTools và ghi lại một lần gõ phím. Rút gọn lại thì nó như sau:

```text
Gõ một phím ở ô "name": 1.800 ms
  SettingsPreview   1.310 ms
  DatePicker x3       380 ms
  40 ô nhập           110 ms
```

Chỉ có tên thay đổi, nên tôi bọc các component còn lại trong `React.memo`. Nó bỏ qua component nào có props giữ nguyên, và ở đây đúng là props giữ nguyên. Lần ghi tiếp theo vẫn là 1.790 ms.

Tôi đã quên rằng `React.memo` chỉ so sánh props. Component gọi `useContext` sẽ render lại mỗi khi giá trị của context đổi, mà giá trị của chúng tôi là một object mới sau mỗi lần gõ phím:

```jsx
setSettings({ ...settings, name: e.target.value });
```

Cả 44 component đều đọc object đó, nên cả 44 đều render lại.

## Chúng tôi đã sửa gì

Giờ mỗi biểu mẫu tự giữ bản nháp của mình, và chỉ ghi vào context chung khi người dùng bấm lưu:

```jsx
function ProfileForm({ saved, onSave }) {
  const [draft, setDraft] = useState(saved);
  return (
    <form onSubmit={(e) => { e.preventDefault(); onSave(draft); }}>
      <input
        value={draft.name}
        onChange={(e) => setDraft({ ...draft, name: e.target.value })}
      />
    </form>
  );
}
```

Khung xem trước đọc bản nháp của biểu mẫu đang mở, 300 ms sau khi người dùng ngừng gõ. Vẫn trên bản sao tài khoản đó, một lần gõ phím giảm từ 1.800 ms xuống 12 ms.

## Cái giá, và những gì chưa rõ

Việc sửa mất một ngày. Khung xem trước giờ hiện chậm hơn chữ 300 ms, và đã có hai người hỏi tôi có phải nó bị hỏng không. Biểu mẫu email và biểu mẫu thông báo còn phải khớp nhau trước khi lưu, nên component cha phải so sánh hai bản nháp. Đoạn đó dài khoảng 60 dòng, và tôi ước gì không phải viết.

Tôi chưa thử trang này trên điện thoại yếu. Bảng chọn ngày vẫn là phần chậm nhất mỗi khi biểu mẫu của nó render, và tôi chưa biết vì sao.
````

## Mẫu của bạn (thêm vào đây)

<!-- Dán đoạn bạn viết hoặc đã sửa ưng ý. Thêm cặp Bad / Good từ các bài AI viết dở. -->
