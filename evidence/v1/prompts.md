# Manual IDE Prompt Pack (`v1`)

Scope: `all` (18 cases). Harness: Antigravity or Claude Code (`with_skill`).

Run each prompt below in a fresh IDE agent session with the `agent-plain-writing` skills installed.
Each block uses the same shared prompt template as the Gemini HTTP API baseline branch.
Save any post-check report after a `<!-- report -->` line at the end of the file.

## api-design-en

Target: `evidence/v1/api-design-en.with_skill.md`

```text
Write a api-design document in English (`en`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Backend developers and QA engineers who implement and test a blog API.

## Brief

### Idea
Design `POST /wp/v2/posts` to create one post. Source: the WordPress REST API reference for posts, endpoint "Create a Post". The rules below are simulated, apart from the field names and allowed values.

### Business rules
- Only the roles `editor` and `author` may create a post. Other roles receive HTTP 403 (`rest_cannot_create`).
- `title` or `content` must be present. If both are missing, the API returns HTTP 400 (`rest_empty_post`).
- `status` is one of `publish`, `future`, `draft`, `pending`, `private`. The default is `draft`.
- Only an `editor` may set `status` to `publish`. An `author` who sends `publish` receives HTTP 403 (`rest_cannot_publish`).
- When `status` is `future`, `date` must be later than the current time. Otherwise the API returns HTTP 400 (`rest_invalid_date`).
- When `slug` is missing, the system builds it from `title`. When the slug already exists, the system adds a numeric suffix.
- Each id in `categories` must exist. An unknown id returns HTTP 400 (`rest_invalid_term`).
- On success, the API returns HTTP 201 and the saved post.
- The maximum length of `title` is not given by the source. Mark it `TBD`.

### Glossary
- `title`: the title of the post.
- `content`: the body of the post.
- `status`: the publication state of the post.
- `slug`: the unique URL part of the post.
- `categories`: list of category ids (integers).

Write the output to `evidence/v1/api-design-en.with_skill.md`.
```

## api-design-ja

Target: `evidence/v1/api-design-ja.with_skill.md`

```text
Write a api-design document in Japanese (`ja`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

ブログAPIを実装・テストするバックエンド開発者とQA担当者。

## Brief

### Idea
1件の投稿を作成する `POST /wp/v2/posts` を設計する。情報源: WordPress REST APIの投稿リファレンス、エンドポイント「Create a Post」。項目名と許可される値を除き、以下の規則は模擬である。

### Business rules
- ロール `editor` と `author` のみが投稿を作成できる。それ以外のロールには HTTP 403 (`rest_cannot_create`) を返す。
- `title` か `content` のどちらかが必要である。両方ない場合は HTTP 400 (`rest_empty_post`) を返す。
- `status` は `publish`、`future`、`draft`、`pending`、`private` のいずれかとする。既定値は `draft` である。
- `status` を `publish` にできるのは `editor` のみである。`author` が `publish` を送ると HTTP 403 (`rest_cannot_publish`) を返す。
- `status` が `future` のとき、`date` は現在時刻より後でなければならない。そうでない場合は HTTP 400 (`rest_invalid_date`) を返す。
- `slug` がない場合、システムは `title` から作る。同じスラッグがすでにある場合は、数字の接尾辞を付ける。
- `categories` の各IDは存在しなければならない。存在しないIDには HTTP 400 (`rest_invalid_term`) を返す。
- 成功した場合は HTTP 201 と保存した投稿を返す。
- `title` の最大長は情報源にない。`TBD` とする。

### Glossary
- `title`: 投稿のタイトル。
- `content`: 投稿の本文。
- `status`: 投稿の公開状態。
- `slug`: 投稿に固有のURLの部分。
- `categories`: カテゴリIDの一覧(整数)。

Write the output to `evidence/v1/api-design-ja.with_skill.md`.
```

## api-design-speed-en

Target: `evidence/v1/api-design-speed-en.with_skill.md`

```text
Write a api-design document in English (`en`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Backend developers and QA engineers who implement and test an order API.

## Brief

### Idea
Design `GET /v1/orders/{order_id}` to read one order. All rules below are simulated.

### Business rules
- Only the roles `owner` and `support` may read an order. Other roles receive HTTP 403 (`order_forbidden`).
- When `order_id` is not a uuid, the API returns HTTP 400 (`order_invalid_id`).
- When no order has that id, the API returns HTTP 404 (`order_not_found`).
- The API responds quickly.
- The response holds `order_id` and `status`. `status` is one of `pending`, `paid`, `shipped`, `cancelled`.
- On success, the API returns HTTP 200 and the order.

### Glossary
- `order_id`: the id of the order (uuid).
- `status`: the state of the order.

Write the output to `evidence/v1/api-design-speed-en.with_skill.md`.
```

## api-design-speed-ja

Target: `evidence/v1/api-design-speed-ja.with_skill.md`

```text
Write a api-design document in Japanese (`ja`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

注文APIを実装・テストするバックエンド開発者とQA担当者。

## Brief

### Idea
1件の注文を読み取る `GET /v1/orders/{order_id}` を設計する。以下の規則はすべて模擬である。

### Business rules
- 注文を読み取れるロールは `owner` と `support` のみ。それ以外のロールは HTTP 403(`order_forbidden`)を受け取る。
- `order_id` が uuid でないとき、APIは HTTP 400(`order_invalid_id`)を返す。
- そのIDの注文がないとき、APIは HTTP 404(`order_not_found`)を返す。
- APIは高速に応答する。
- レスポンスには `order_id` と `status` が入る。`status` は `pending`、`paid`、`shipped`、`cancelled` のいずれか。
- 成功時、APIは HTTP 200 と注文を返す。

### Glossary
- `order_id`: 注文のID(uuid)。
- `status`: 注文の状態。

Write the output to `evidence/v1/api-design-speed-ja.with_skill.md`.
```

## api-design-speed-vi

Target: `evidence/v1/api-design-speed-vi.with_skill.md`

```text
Write a api-design document in Vietnamese (`vi`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Lập trình viên backend và QA triển khai, kiểm thử một API đơn hàng.

## Brief

### Idea
Thiết kế `GET /v1/orders/{order_id}` để đọc một đơn hàng. Mọi quy tắc dưới đây là giả lập.

### Business rules
- Chỉ vai trò `owner` và `support` được đọc đơn hàng. Vai trò khác nhận HTTP 403 (`order_forbidden`).
- Khi `order_id` không phải uuid, API trả HTTP 400 (`order_invalid_id`).
- Khi không có đơn hàng nào mang id đó, API trả HTTP 404 (`order_not_found`).
- API trả lời nhanh.
- Phản hồi có `order_id` và `status`. `status` là một trong `pending`, `paid`, `shipped`, `cancelled`.
- Khi thành công, API trả HTTP 200 và đơn hàng.

### Glossary
- `order_id`: id của đơn hàng (uuid).
- `status`: trạng thái của đơn hàng.

Write the output to `evidence/v1/api-design-speed-vi.with_skill.md`.
```

## api-design-vi

Target: `evidence/v1/api-design-vi.with_skill.md`

```text
Write a api-design document in Vietnamese (`vi`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Lập trình viên backend và QA triển khai, kiểm thử một API blog.

## Brief

### Idea
Thiết kế `POST /wp/v2/posts` để tạo một bài viết. Nguồn: tài liệu WordPress REST API về posts, endpoint "Create a Post". Các quy tắc dưới đây là giả lập, trừ tên trường và giá trị cho phép.

### Business rules
- Chỉ role `editor` và `author` được tạo bài viết. Role khác nhận HTTP 403 (`rest_cannot_create`).
- Phải có `title` hoặc `content`. Nếu thiếu cả hai, API trả HTTP 400 (`rest_empty_post`).
- `status` là một trong `publish`, `future`, `draft`, `pending`, `private`. Mặc định là `draft`.
- Chỉ `editor` được đặt `status` là `publish`. `author` gửi `publish` nhận HTTP 403 (`rest_cannot_publish`).
- Khi `status` là `future`, `date` phải sau thời điểm hiện tại. Nếu không, API trả HTTP 400 (`rest_invalid_date`).
- Khi thiếu `slug`, hệ thống tạo từ `title`. Khi slug đã tồn tại, hệ thống thêm hậu tố số.
- Mỗi id trong `categories` phải tồn tại. Id không có trả HTTP 400 (`rest_invalid_term`).
- Khi thành công, API trả HTTP 201 và bài viết đã lưu.
- Nguồn không nêu độ dài tối đa của `title`. Ghi `TBD`.

### Glossary
- `title`: tiêu đề bài viết.
- `content`: nội dung bài viết.
- `status`: trạng thái xuất bản của bài viết.
- `slug`: phần URL duy nhất của bài viết.
- `categories`: danh sách id danh mục (số nguyên).

Write the output to `evidence/v1/api-design-vi.with_skill.md`.
```

## common-en

Target: `evidence/v1/common-en.with_skill.md`

```text
Write a common document in English (`en`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Backend engineers reading an internal maintenance notice in the platform changelog.

## Brief

### Summary
The staging PostgreSQL cluster (`db-stage-02`) moves from 16 GB to 32 GB of RAM on 2026-12-03 at 04:00 UTC. The resize takes 8 minutes, during which staging connections drop and queued CI jobs retry after 30 seconds. Connection strings and credentials stay unchanged.

### Reader
Backend engineers who run integration tests against staging and need the exact window and impact.

### Words to use or avoid
- Use: `staging`, `cluster`, `downtime`.
- Avoid: `seamless`, `leverage`, `synergy`, `we`, `our`.

Write the output to `evidence/v1/common-en.with_skill.md`.
```

## common-ja

Target: `evidence/v1/common-ja.with_skill.md`

```text
Write a common document in Japanese (`ja`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

プラットフォームの変更履歴で社内メンテナンス通知を読むバックエンドエンジニア。

## Brief

### Summary
ステージング環境の PostgreSQL クラスター（`db-stage-02`）は、2026-12-03 04:00 UTC にメモリを 16 GB から 32 GB へ増設します。作業には 8 分かかり、その間ステージングへの接続は切断され、待機中の CI ジョブは 30 秒後に再試行されます。接続文字列と認証情報は変わりません。

### Reader
ステージング環境で結合テストを実行するバックエンドエンジニア。正確な作業時間と影響範囲だけが必要。

### Words to use or avoid
- Use: `ステージング`, `クラスター`, `停止時間`.
- Avoid: `シームレス`, `最適化`, `私`, `私たち`.

Write the output to `evidence/v1/common-ja.with_skill.md`.
```

## common-vi

Target: `evidence/v1/common-vi.with_skill.md`

```text
Write a common document in Vietnamese (`vi`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Kỹ sư backend đọc thông báo bảo trì nội bộ trong bảng tin hệ thống.

## Brief

### Summary
Cụm PostgreSQL môi trường staging (`db-stage-02`) nâng RAM từ 16 GB lên 32 GB vào 04:00 UTC ngày 2026-12-03. Quá trình nâng cấp mất 8 phút; trong lúc này các kết nối tới staging bị ngắt và job CI đang chờ sẽ thử lại sau 30 giây. Chuỗi kết nối và thông tin đăng nhập giữ nguyên.

### Reader
Kỹ sư backend chạy test tích hợp trên staging, cần biết đúng khung giờ và ảnh hưởng.

### Words to use or avoid
- Use: `staging`, `cụm`, `thời gian gián đoạn`.
- Avoid: `liền mạch`, `tối ưu hóa`, `tôi`, `chúng tôi`.

Write the output to `evidence/v1/common-vi.with_skill.md`.
```

## essay-en

Target: `evidence/v1/essay-en.with_skill.md`

```text
Write a essay document in English (`en`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

General readers of a personal essay column.

## Brief

### Summary
A writer remembers the first week of moving to a new city for university. The room was rented and bare. Their father had repaired an old desk fan and packed it in a cardboard box. The writer plugged it in on the third afternoon, and the room felt lived in for the first time.

### Main points
1. The rented room felt empty for the first 3 days.
2. The father said nothing about money and only explained how to change the fuse.
3. The fan turning on was the moment the room felt like home.

### Reader
Adults who remember leaving home and want a quiet, honest story, not advice.

### Voice
First person, calm, concrete. Show the moment through objects and small actions.

### Sample paragraph
My suitcase sat in the corner with its broken zipper tied shut by a piece of twine.

### Words to use or avoid
- Use: `fan`, `fuse`, `twine`, `room`.
- Avoid: `unforgettable`, `wonderful`, `lesson`, `in conclusion`.

Write the output to `evidence/v1/essay-en.with_skill.md`.
```

## essay-ja

Target: `evidence/v1/essay-ja.with_skill.md`

```text
Write a essay document in Japanese (`ja`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

エッセイ欄の一般読者。

## Brief

### Summary
書き手は、大学のために知らない街へ引っ越した最初の週を思い出す。借りた部屋は何もなかった。父は古い卓上扇風機を直し、段ボール箱に入れて持たせた。3日目の午後にコンセントを差すと、部屋に初めて人の気配が生まれた。

### Main points
1. 借りた部屋は最初の3日間、空っぽに感じた。
2. 父はお金の話をせず、ヒューズの替え方だけを教えた。
3. 扇風機が回った瞬間、部屋が家になった。

### Reader
家を離れた経験があり、助言ではなく静かで正直な話を読みたい大人。

### Voice
一人称、落ち着いた調子、具体的に。物と小さな動作で場面を見せる。

### Sample paragraph
隅に置いたスーツケースは、壊れたファスナーを紐で結んだままだった。

### Words to use or avoid
- 使う: `扇風機`、`ヒューズ`、`紐`、`部屋`。
- 避ける: `忘れられない`、`素晴らしい`、`教訓`、`結論として`。

Write the output to `evidence/v1/essay-ja.with_skill.md`.
```

## essay-vi

Target: `evidence/v1/essay-vi.with_skill.md`

```text
Write a essay document in Vietnamese (`vi`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Độc giả phổ thông của một chuyên mục tản văn.

## Brief

### Summary
Một người viết nhớ tuần đầu tiên chuyển lên thành phố học đại học. Căn phòng thuê trống trơn. Bố đã sửa một chiếc quạt bàn cũ và gói vào thùng các tông. Chiều ngày thứ ba, người viết cắm quạt vào ổ điện, và căn phòng lần đầu có cảm giác có người ở.

### Main points
1. Căn phòng thuê trống trong 3 ngày đầu.
2. Bố không nhắc chuyện tiền, chỉ dặn cách thay cầu chì.
3. Lúc quạt quay là lúc căn phòng giống một mái nhà.

### Reader
Người lớn từng xa nhà, muốn đọc một câu chuyện lặng lẽ, thật, không phải lời khuyên.

### Voice
Ngôi thứ nhất, bình tĩnh, cụ thể. Cho thấy khoảnh khắc qua đồ vật và việc nhỏ.

### Sample paragraph
Chiếc vali để góc phòng, khóa kéo hỏng, buộc tạm bằng một đoạn dây ni lông.

### Words to use or avoid
- Dùng: `quạt`, `cầu chì`, `dây`, `căn phòng`.
- Tránh: `khó quên`, `tuyệt vời`, `bài học`, `tóm lại`.

Write the output to `evidence/v1/essay-vi.with_skill.md`.
```

## tech-blog-en

Target: `evidence/v1/tech-blog-en.with_skill.md`

```text
Write a tech-blog document in English (`en`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Independent bakery and cafe owners who manage daily stock on spreadsheets and are not software engineers.

## Brief

### Summary
Last month a small bakery switched from paper order slips to a shared online sheet with automatic low-stock alerts. Before the switch, the shop ran out of flour twice in 3 weeks and threw away 18 kg of unsold dough in those 3 weeks. The first alert, set at 10 kg, came too late because the supplier needs 2 days to deliver and the shop uses about 8 kg a day. After moving the alert to 20 kg, waste dropped to 4 kg per week and the shop had no stockout in the next 4 weeks. In the first week, staff forgot to update the sheet twice, so the owner taped a printed reminder next to the till.

### Main points
1. Paper slips hide what is running low until the shelf is empty.
2. One shared sheet with a fixed reorder number prevents panic buying.
3. Checking the sheet takes 5 minutes at closing time.

### Reader
Shop owners with no technical background who want practical steps, not software jargon.

### Voice
First person ("I", "you"), plain and practical, like one shop owner talking to another over coffee.

### Sample paragraph
I used to count flour bags by hand every Sunday night. Twice in three weeks, we still ran out before noon on Tuesday.

The first alert I set was 10 kg. It went off on a Thursday evening, and we still ran out on Saturday morning. The supplier needs two days, and we go through about 8 kg a day.

### Words to use or avoid
- Use: `sheet`, `alert`, `stock`.
- Avoid: `database`, `webhook`, `pipeline`, `leverage`, `seamless`.

Write the output to `evidence/v1/tech-blog-en.with_skill.md`.
```

## tech-blog-ja

Target: `evidence/v1/tech-blog-ja.with_skill.md`

```text
Write a tech-blog document in Japanese (`ja`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Webサービスの運用を担当する開発者（実務経験2〜4年）。

## Brief

### Summary
バッチ処理のタイムアウトを30秒から120秒に延ばしたところ、別のジョブが詰まり、朝8時の集計が45分遅れました。原因は1回の処理で5万件をまとめて読み込んでいたことでした。最初はメモリ不足を疑い、サーバーのメモリを8GBから16GBに増やしましたが、遅延は変わりませんでした。ログを見ると、5万件を読む1回の処理に平均95秒かかり、同じ時間帯の請求ジョブがロック待ちになっていました。1000件ずつの分割処理に変えたところ、1回あたり4秒で終わるようになりました。

### Main points
1. タイムアウトを延ばすだけでは、詰まりの原因は消えない。
2. 1回あたりの処理件数を1000件に制限すると、メモリ使用量も安定する。
3. 失敗したチャンクだけを再実行できるようにすると、朝の復旧が5分で済む。

### Reader
バッチ処理やデータベースの基本を知っている開発者。

### Voice
です・ます調。同僚に実体験を話すような率直な語り口。失敗を隠さない。

### Sample paragraph
タイムアウトを30秒から120秒に延ばした日、問題は解決したと思っていました。翌朝の8時、監視画面が真っ赤になるまでは。

最初に疑ったのはメモリでした。8GBを16GBに増やしても、翌朝の集計はまた遅れました。

### Words to use or avoid
- 使う: `バッチ`, `タイムアウト`, `チャンク`.
- 避ける: `包括的`, `シームレス`, `と言えるでしょう`.

Write the output to `evidence/v1/tech-blog-ja.with_skill.md`.
```

## tech-blog-vi

Target: `evidence/v1/tech-blog-vi.with_skill.md`

```text
Write a tech-blog document in Vietnamese (`vi`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Lập trình viên backend có 2–5 năm kinh nghiệm, đang vận hành dịch vụ web nhỏ.

## Brief

### Summary
Nhóm của bạn từng đặt cache 15 phút cho trang danh sách sản phẩm để giảm tải database. Sau một đợt giảm giá, khách vẫn thấy giá cũ trong 12 phút và đặt nhầm 40 đơn. Nhóm thử giảm TTL xuống 15 giây trước, nhưng tải database tăng gấp đôi nên bỏ cách đó. Nhóm đã sửa bằng cách xóa cache theo sự kiện cập nhật giá và đặt TTL dự phòng 60 giây. Trên staging, sự kiện xóa cache chạy trước khi transaction ghi giá commit, nên cache nạp lại giá cũ; nhóm chuyển việc phát sự kiện sang sau commit.

### Main points
1. Cache theo thời gian cố định dễ gây lệch dữ liệu khi giá đổi đột ngột.
2. Xóa cache ngay khi ghi dữ liệu mới giúp giảm độ trễ cập nhật xuống dưới 1 giây.
3. Giữ TTL ngắn (60 giây) làm lưới an toàn nếu sự kiện bị mất.

### Reader
Lập trình viên backend quen SQL và Redis, chưa từng gặp sự cố lệch cache khi lưu lượng tăng gấp 3 lần.

### Voice
Ngôi thứ nhất ("tôi", "bạn"), thẳng thắn như kể lại cho đồng nghiệp ngồi cạnh, thừa nhận sai lầm.

### Sample paragraph
Tôi từng nghĩ tăng TTL lên 15 phút là cách nhanh nhất để cứu database. Mọi thứ êm đẹp suốt 2 tháng, cho tới sáng thứ Sáu khi bảng giá đổi lúc 9 giờ.

Bản sửa đầu tiên của tôi còn sai. Sự kiện xóa cache bắn ra trước khi transaction commit, và request kế tiếp nạp lại đúng cái giá cũ vào cache.

### Words to use or avoid
- Dùng: `cache`, `TTL`, `database`.
- Tránh: `tối ưu hóa`, `mạnh mẽ`, `đóng vai trò quan trọng`.

Write the output to `evidence/v1/tech-blog-vi.with_skill.md`.
```

## user-guide-en

Target: `evidence/v1/user-guide-en.with_skill.md`

```text
Write a user-guide document in English (`en`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

New store clerks who use the KoraPOS tablet app to export daily sales reports.

## Brief

### Feature
Export a daily sales summary as a CSV file from KoraPOS on an iPad or Android tablet.

### Steps
1. Open **KoraPOS** and tap **Reports** in the bottom bar.
2. Select **Daily Sales** and pick one date from the calendar (up to 90 days back).
3. Tap **Export CSV**, then choose **Save to Files** or **Send to Email**.
4. Wait up to 15 seconds for the file `sales-YYYY-MM-DD.csv` to appear.

### Reader
Store clerks with no technical background who need exact button names and quick fixes when export fails.

### Common errors
- **Nothing happens after Export CSV**: the tablet is offline; connect to Wi-Fi and tap **Export CSV** again.
- **File is empty (0 bytes)**: no paid orders exist for that date; pick a different date.
- **Send to Email fails**: the store email is not set; ask the manager to add it under **Settings** > **Store Profile**.

Write the output to `evidence/v1/user-guide-en.with_skill.md`.
```

## user-guide-ja

Target: `evidence/v1/user-guide-ja.with_skill.md`

```text
Write a user-guide document in Japanese (`ja`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

タブレットの KoraPOS アプリを使って、日次の売上レポートを出力する店舗スタッフ。

## Brief

### Feature
iPad または Android タブレットの KoraPOS から、日次売上サマリーを CSV ファイルとして出力する。

### Steps
1. **KoraPOS** を開き、下部バーの **レポート** をタップします。
2. **日次売上** を選び、カレンダーから日付を 1 つ指定します（過去 90 日まで）。
3. **CSV出力** をタップし、**ファイルに保存** または **メール送信** を選びます。
4. `sales-YYYY-MM-DD.csv` が作成されるまで最大 15 秒待ちます。

### Reader
IT に詳しくない店舗スタッフ。正確なボタン名と、失敗したときの簡単な対処法だけを知りたい。

### Common errors
- **CSV出力を押しても反応しない**: オフライン状態です。Wi-Fi に接続してからもう一度 **CSV出力** をタップします。
- **ファイルが空（0 バイト）**: 指定した日に支払い済みの注文がありません。別の日を選びます。
- **メール送信が失敗する**: 店舗メールが未設定です。店長に **設定** > **店舗プロフィール** での登録を依頼します。

Write the output to `evidence/v1/user-guide-ja.with_skill.md`.
```

## user-guide-vi

Target: `evidence/v1/user-guide-vi.with_skill.md`

```text
Write a user-guide document in Vietnamese (`vi`).
Use only the facts in the Brief below. Do not invent facts, numbers, or names.
Return only the document body in Markdown, with no preamble or commentary.

## Audience

Nhân viên thu ngân mới dùng ứng dụng KoraPOS trên máy tính bảng để xuất báo cáo bán hàng cuối ngày.

## Brief

### Feature
Xuất bảng tổng kết bán hàng theo ngày ra tệp CSV từ KoraPOS trên iPad hoặc máy tính bảng Android.

### Steps
1. Mở **KoraPOS** và chạm **Báo cáo** ở thanh dưới cùng.
2. Chọn **Doanh thu ngày** và chọn một ngày trên lịch (tối đa 90 ngày trước).
3. Chạm **Xuất CSV**, rồi chọn **Lưu vào tệp** hoặc **Gửi qua email**.
4. Chờ tối đa 15 giây để tệp `sales-YYYY-MM-DD.csv` xuất hiện.

### Reader
Nhân viên cửa hàng không rành kỹ thuật, cần đúng tên nút trên màn hình và cách xử lý nhanh khi xuất lỗi.

### Common errors
- **Chạm Xuất CSV nhưng không thấy gì**: máy đang mất mạng; kết nối Wi-Fi rồi chạm **Xuất CSV** lại.
- **Tệp rỗng (0 byte)**: ngày đó chưa có đơn đã thanh toán; chọn ngày khác.
- **Gửi qua email thất bại**: chưa cài email cửa hàng; nhờ quản lý thêm trong **Cài đặt** > **Hồ sơ cửa hàng**.

Write the output to `evidence/v1/user-guide-vi.with_skill.md`.
```
