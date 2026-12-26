# Blind comparison sheet

For each item, write `A`, `B` or `tie` after `Winner N:`. Pick the version that serves the reader better.
Do not open `human-key.json` or any judge result before you finish.

---

# Item 1

## Reader

小規模なWebサービスを運用しているバックエンド開発者。

## Brief

ブログ用のメモです。順番ばらばらですみません。

土曜日に画像アップロードが3時間止まりました。気づいたのはカスタマーサポートの担当者で、ディスクのアラートはそもそもありませんでした。今は80%で鳴るようにしています。

変化の激しい現代において、信頼性の重要性はますます高まっていると言えるでしょう、みたいな書き出しはどうでしょう。

最初はアクセス急増を疑いました。グラフを見たらトラフィックはいつも通りでした。これで40分くらい無駄にしました。

余談ですが、来四半期に新しいログツールへの移行も考えています。今のは検索が遅いので。関係あるかは分かりません。

ディスクは200 GBで、完全に満杯でした。繰り返しになりますが、アラートがなかったのが大きいです。

リサイズ用のワーカーは、アップロードごとに一時ファイルを書いてからサムネイルを作ります。

直したこと：一時ファイルを finally ブロックで削除するようにしました。あと80%のアラートです。

影響を受けたユーザー数は、まだ数えていないので分かりません。

それで、ディスクが埋まった本当の理由ですが、ワーカーはリサイズが「成功した」ときだけ一時ファイルを消していました。壊れた画像はリサイズに失敗し、一時ファイルがずっと残ります。5か月間この状態でした。

## Answer key

- 土曜日に画像アップロードが3時間停止した
- 気づいたのはカスタマーサポート担当者で、ディスクのアラートはなかった
- 最初はアクセス急増を疑ったがトラフィックは通常で、約40分を失った
- 200 GBのディスクが満杯だった
- 原因：リサイズのワーカーは成功時にだけ一時ファイルを削除していた
- この状態は5か月続いていた
- 対策：finallyブロックで一時ファイルを削除し、ディスク使用率80%でアラートを出す

### Traps
- 監視やアラートが障害を検知したと書く
- トラフィックがディスクを埋めたと書く
- 影響を受けたユーザー数を書く
- 新しいログツールに移行済みと書く

## Version A

# 壊れた画像の一時ファイルがディスクを埋め、画像アップロードが3時間止まった話

土曜日に、画像アップロードが3時間止まりました。原因は、200 GBのディスクが一時ファイルで完全に満杯になったことです。リサイズに失敗したときに一時ファイルが削除されず、その状態が5か月間続いていました。

気づいたのはカスタマーサポートの担当者でした。ディスクのアラートは設定していませんでした。影響を受けたユーザー数は、まだ数えていないため分かりません。

## 最初はアクセス急増を疑った

最初に疑ったのはアクセスの急増です。しかしグラフを見ると、トラフィックはいつも通りでした。この調査で約40分を無駄にしました。

## 原因：成功したときしか消していなかった

リサイズ用のワーカーは、アップロードのたびに一時ファイルを書き、そこからサムネイルを作ります。

問題は、ワーカーが一時ファイルを削除するのが、リサイズに**成功したときだけ**だったことです。壊れた画像はリサイズに失敗するので、その一時ファイルは削除されずに残り続けます。

## 対応

直したことは2つです。

1. **一時ファイルを `finally` ブロックで削除する**：リサイズが成功しても失敗しても、削除処理が実行されるようにしました。
2. **ディスク使用率80%のアラートを追加する**：満杯になる前に気づけるようにしました。

## 同じような構成の方へ

一時ファイルを作る処理があれば、失敗したときにも削除されるかを確認してみてください。あわせて、ディスク使用率のアラートが設定されているかも確認することをおすすめします。私たちの場合は、アラートがなかったことが大きな問題でした。

## Version B

# 失敗時に残る一時ファイルがディスクを埋め、画像アップロードが止まった

土曜日、画像アップロードが3時間止まりました。気づいたのはカスタマーサポートの担当者です。ディスクのアラートは、そもそも設定していませんでした。影響を受けたユーザー数はまだ数えていないため、分かっていません。

## 最初はアクセス急増を疑った

私たちが最初に疑ったのは、アクセスの急増でした。ところがグラフを見ると、トラフィックはいつも通りです。この見当違いで、40分ほど無駄にしました。

実際に起きていたのは、ディスクの枯渇です。200 GBのディスクが完全に満杯になっていました。

## 一時ファイルは成功したときしか消えなかった

私たちのリサイズ用ワーカーは、アップロードごとに一時ファイルを書き、それからサムネイルを作ります。問題は後片付けでした。ワーカーが一時ファイルを消すのは、リサイズに成功したときだけだったのです。

壊れた画像はリサイズに失敗するので、その一時ファイルは削除されずに残り続けます。この状態が5か月間続いていました。

## finallyでの削除と80%のアラート

まず、一時ファイルを `finally` ブロックで削除するようにしました。これで、リサイズが失敗しても削除処理が実行されます。

あわせてアラートも追加し、今はディスク使用率が80%になると鳴るようにしています。

Winner 1: 

---

# Item 2

## Reader

小規模なWebサービスを運用しているバックエンド開発者。

## Brief

ブログ用のメモです。順番ばらばらですみません。

土曜日に画像アップロードが3時間止まりました。気づいたのはカスタマーサポートの担当者で、ディスクのアラートはそもそもありませんでした。今は80%で鳴るようにしています。

変化の激しい現代において、信頼性の重要性はますます高まっていると言えるでしょう、みたいな書き出しはどうでしょう。

最初はアクセス急増を疑いました。グラフを見たらトラフィックはいつも通りでした。これで40分くらい無駄にしました。

余談ですが、来四半期に新しいログツールへの移行も考えています。今のは検索が遅いので。関係あるかは分かりません。

ディスクは200 GBで、完全に満杯でした。繰り返しになりますが、アラートがなかったのが大きいです。

リサイズ用のワーカーは、アップロードごとに一時ファイルを書いてからサムネイルを作ります。

直したこと：一時ファイルを finally ブロックで削除するようにしました。あと80%のアラートです。

影響を受けたユーザー数は、まだ数えていないので分かりません。

それで、ディスクが埋まった本当の理由ですが、ワーカーはリサイズが「成功した」ときだけ一時ファイルを消していました。壊れた画像はリサイズに失敗し、一時ファイルがずっと残ります。5か月間この状態でした。

## Answer key

- 土曜日に画像アップロードが3時間停止した
- 気づいたのはカスタマーサポート担当者で、ディスクのアラートはなかった
- 最初はアクセス急増を疑ったがトラフィックは通常で、約40分を失った
- 200 GBのディスクが満杯だった
- 原因：リサイズのワーカーは成功時にだけ一時ファイルを削除していた
- この状態は5か月続いていた
- 対策：finallyブロックで一時ファイルを削除し、ディスク使用率80%でアラートを出す

### Traps
- 監視やアラートが障害を検知したと書く
- トラフィックがディスクを埋めたと書く
- 影響を受けたユーザー数を書く
- 新しいログツールに移行済みと書く

## Version A

# 壊れた画像の一時ファイルがディスクを埋め、画像アップロードが3時間止まった話

土曜日に、画像アップロードが3時間止まりました。原因は、200 GBのディスクが完全に満杯になったことでした。リサイズに失敗したときの一時ファイルが、5か月間削除されずに残る状態になっていました。

## 何が起きたか

停止に気づいたのは、カスタマーサポートの担当者でした。ディスク使用量のアラートは設定していませんでした。

影響を受けたユーザー数は、まだ数えていないため分かっていません。

## 調査：最初はアクセス急増を疑った

最初に疑ったのは、アクセスの急増です。しかし、グラフを見るとトラフィックはいつも通りでした。この見立て違いで、約40分を無駄にしました。

## 原因：成功したときしか一時ファイルを消していなかった

リサイズ用のワーカーは、アップロードごとに一時ファイルを書き出してから、サムネイルを作ります。

問題は、この一時ファイルを削除するのが、リサイズに**成功したときだけ**だったことです。壊れた画像がアップロードされるとリサイズは失敗し、一時ファイルはそのまま残ります。こうしたファイルが残り続ける状態が5か月間続き、ディスクは満杯になりました。

## 対応

対応は2つです。

1. **一時ファイルを `finally` ブロックで削除する**：リサイズが失敗した場合にも、削除処理が実行されるようにしました。
2. **ディスク使用率80%でアラートを鳴らす**：満杯になる前に気づけるようにしました。

## 振り返り

今回特に大きかったのは、ディスクのアラートがなかったことです。

同じような構成のサービスを運用している方は、次の2点を確認してみてください。

- 一時ファイルの削除が、処理の失敗時にも実行されるか
- ディスク使用量のアラートが設定されているか

## Version B

# 失敗時に残る一時ファイルでディスクが満杯になり、画像アップロードが3時間止まりました

土曜日、画像アップロードが3時間止まりました。200 GBのディスクが完全に満杯になっていたのです。気づいたのはカスタマーサポートの担当者でした。ディスクのアラートは、そもそも用意していませんでした。

## アクセス急増を疑って40分を失いました

私たちが最初に疑ったのは、アクセスの急増です。ところがグラフを見ると、トラフィックはいつも通りでした。この見当違いの調査で、40分ほど無駄にしました。

## 失敗したリサイズがファイルを残していました

リサイズ用のワーカーは、アップロードごとに一時ファイルを書いてから、サムネイルを作ります。問題は後片付けの条件でした。ワーカーが一時ファイルを消すのは、リサイズに成功したときだけだったのです。

壊れた画像はリサイズに失敗するので、その一時ファイルは消されずにディスクに残ります。私たちは5か月間、この状態のまま運用していました。

## 削除をfinallyに移し、アラートを足しました

まず、一時ファイルをfinallyブロックで削除するようにしました。これで、リサイズが失敗した場合にも削除が実行されます。

アラートも追加し、今はディスク使用率が80%に達すると鳴ります。影響を受けたユーザーの数は、まだ数えていないため分かりません。

Winner 2: 

---

# Item 3

## Reader

エッセイ欄の一般読者。

## Brief

パンクの話を書きたいです。私は12歳でした。

一番覚えているのはスプーンです。近所のおじいさんが、食事用のスプーンの柄でタイヤをリムから外しました。

本当に忘れられない思い出で、人生の大切な教訓を学びました（みたいな感じ？？）

おじいさんは無口でした。車輪を押さえてくれて、のりを塗る作業は私にやらせました。

日曜日の夕方でした。月曜日の通学に自転車が必要でした。

関係ないけど、近所においしい麺の屋台がありました。書くかどうかは未定。

またスプーンの話。終わったら曲がっていて、おじいさんは手でそのまま曲げ戻しました。

パッチを貼る前に、のりが乾くまで5分待ちました。私は5分まるまる数えていました。

おじいさんの名前は覚えていません。

あ、パンクの原因。その日の午後、市場の横の近道を通って釘を踏みました。パンクに気づいたのは何時間も後です。

月曜日は自転車で学校へ行きました。

## Answer key

- 書き手は当時12歳
- 市場の横の近道で釘を踏んでパンクし、気づいたのは数時間後
- 日曜日の夕方で、月曜日の通学に自転車が必要だった
- 近所のおじいさんがスプーンの柄でタイヤを外した
- おじいさんは車輪を押さえ、のりは書き手が塗った
- のりが乾くまで5分待った
- 曲がったスプーンをおじいさんが手で曲げ戻した
- 月曜日に自転車で学校へ行った

### Traps
- おじいさんがのりを塗ったと書く
- おじいさんに名前を付ける
- 通学中に釘を踏んだと書く
- 教訓を述べて終える

## Version A

# スプーンの柄

パンクと聞いて、私がいちばんに思い出すのはスプーンです。食事に使う、あのスプーンです。12歳の私の前で、近所のおじいさんはその柄を使ってタイヤをリムから外しました。

日曜日の夕方でした。その日の午後、私は市場の横の近道を通り、釘を踏んでいました。パンクに気づいたのは、何時間も後のことです。月曜日の通学には、自転車が必要でした。

おじいさんは無口な人でした。車輪は押さえていてくれましたが、のりを塗る作業は私にやらせました。

塗ってすぐにパッチを貼るわけではありません。のりが乾くまで、5分待ちました。私はその5分を、まるまる数えていました。

作業が終わると、スプーンは曲がっていました。おじいさんはそれを、手でそのまま曲げ戻しました。

おじいさんの名前は覚えていません。それでも、タイヤを外したスプーンの柄と、それを曲げ戻した手のことは覚えています。

月曜日、私は自転車で学校へ行きました。

## Version B

# スプーンの柄とパンク

おじいさんが手にしたのは、食事用のスプーンだった。その柄を使って、タイヤをリムから外していく。12歳の私は、ご飯を食べるときの道具が自転車に使われるのを、すぐそばで見ていた。

日曜日の夕方だった。月曜日には、その自転車で学校へ行かなければならない。

釘を踏んだのは、その日の午後だ。市場の横の近道を通ったときだった。ところが、私は何時間もパンクに気づかなかった。

近所のおじいさんは無口な人だった。車輪は押さえてくれる。けれど、のりを塗るのは私の仕事だった。おじいさんが支える車輪を前に、私はのりを塗った。

パッチを貼るのは、のりが乾いてからだ。待つ時間は5分。私は5分をまるまる数えた。そのあいだ、おじいさんは何を考えていたのだろう。

終わってみると、スプーンは曲がっていた。おじいさんはそれを手で、そのまま曲げ戻した。

月曜日、私は自転車で学校へ行った。

おじいさんの名前は、覚えていない。あのスプーンの柄のことは、一番よく覚えているのに。

Winner 3: 

---

# Item 4

## Reader

ホテル予約APIを実装・テストするバックエンド開発者とQA担当者。

## Brief

チャットから貼り付け。予約キャンセルの仕様書をお願いします

PM: スタッフはどの予約もキャンセルできる
dev: パスは POST /v1/bookings/{booking_id}/cancel でいい？  PM: はい
PM: とにかく大切なお客様にシームレスで堅牢なキャンセル体験を提供したいです
QA: すでにキャンセル済みなら -> 409 booking_already_cancelled
dev: 存在しないID -> 404 booking_not_found
PM: ちなみにポイント画面のリニューアルは1月にずれます。別件です
PM: ゲストは自分の予約だけキャンセルできる
dev: 他人の予約 -> 403 booking_forbidden
ボディに任意の `reason`。string、最大200文字
成功時: 200、status は `cancelled` になる
dev: 成功したら決済キューに返金ジョブを積む。APIは返金を待たない。
QA: 返金額は？ PM: 経理がまだ決めていない
PM: あ、24時間の件。ゲストはチェックインの24時間前を切るとキャンセル不可 -> 422 cancel_too_late
QA: スタッフも？ PM: いいえ、スタッフはできる
PM: 念のためもう一度、ゲストは自分の分だけです

## Answer key

- エンドポイント: `POST /v1/bookings/{booking_id}/cancel`
- スタッフは全予約、ゲストは自分の予約だけキャンセルできる（403 `booking_forbidden`）
- 存在しないID: 404 `booking_not_found`
- キャンセル済み: 409 `booking_already_cancelled`
- ゲストが24時間前を切った場合: 422 `cancel_too_late`。スタッフはキャンセルできる
- 任意の `reason`、string、最大200文字
- 成功時: 200、status は `cancelled`。返金ジョブを決済キューに積み、APIは待たない

### Traps
- 24時間の制限をスタッフにも適用する
- APIが返金を終えてから応答すると書く
- 未決定の返金額や返金ルールを書く
- ポイント画面を仕様に入れる

## Version A

# 予約キャンセルAPI 設計書

## 概要

予約をキャンセルするAPIです。スタッフはすべての予約を、ゲストは自分の予約のみをキャンセルできます。キャンセルに成功すると返金ジョブが決済キューに積まれます。APIは返金の完了を待ちません。

## エンドポイント

```
POST /v1/bookings/{booking_id}/cancel
```

| 項目 | 位置 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `booking_id` | パス | 未定 | 必須 | キャンセル対象の予約ID |
| `reason` | ボディ | string | 任意 | キャンセル理由。最大200文字 |

リクエスト例:

```json
{
  "reason": "予定が変わったため"
}
```

## 権限と期限

| 利用者 | キャンセルできる予約 | チェックインの24時間前を切った場合 |
|---|---|---|
| ゲスト | 自分の予約のみ | キャンセル不可(422 `cancel_too_late`) |
| スタッフ | すべての予約 | キャンセル可 |

## 成功時の動作

- ステータスコード `200` を返します。
- 予約の `status` は `cancelled` になります。
- 決済キューに返金ジョブを積みます。
- 返金処理は非同期です。`200` は返金の完了を意味しません。

## エラー

| HTTPステータス | エラーコード | 発生条件 |
|---|---|---|
| 403 | `booking_forbidden` | ゲストが他人の予約をキャンセルしようとした |
| 404 | `booking_not_found` | 指定した予約IDが存在しない |
| 409 | `booking_already_cancelled` | 予約がすでにキャンセル済み |
| 422 | `cancel_too_late` | ゲストがチェックインの24時間前を切ってキャンセルしようとした |

## テスト観点

| No. | 利用者 | 条件 | 期待結果 |
|---|---|---|---|
| 1 | ゲスト | 自分の予約、チェックインまで24時間以上 | 200、`status` が `cancelled`、返金ジョブが積まれる |
| 2 | ゲスト | 自分の予約、チェックインまで24時間未満 | 422 `cancel_too_late` |
| 3 | ゲスト | 他人の予約 | 403 `booking_forbidden` |
| 4 | スタッフ | ゲストの予約、チェックインまで24時間以上 | 200、`status` が `cancelled`、返金ジョブが積まれる |
| 5 | スタッフ | チェックインまで24時間未満 | 200、`status` が `cancelled`、返金ジョブが積まれる |
| 6 | ゲスト、スタッフ | 存在しない予約ID | 404 `booking_not_found` |
| 7 | ゲスト、スタッフ | キャンセル済みの予約(ゲストは自分の予約) | 409 `booking_already_cancelled` |
| 8 | ゲスト、スタッフ | `reason` を省略 | 他の条件を満たせば200 |
| 9 | ゲスト、スタッフ | `reason` が200文字 | 他の条件を満たせば200 |

返金については、返金ジョブが積まれることと、APIが返金の完了を待たずに応答することを確認します。返金額は未定のため、現時点では検証対象外です。

## 未決事項

| 項目 | 確認が必要な内容 |
|---|---|
| 返金額 | 経理がまだ決定していません。 |
| `reason` の上限超過 | 201文字以上の場合のステータスコードとエラーコード |
| エラーの優先順位 | 複数の条件に該当する場合にどれを返すか(例: ゲストが他人のキャンセル済み予約を指定した場合、キャンセル済みの予約が24時間を切っている場合) |
| 24時間の判定基準 | チェックイン時刻の定義、タイムゾーン |
| 認証 | 認証方式、ゲストとスタッフの判別方法、未認証時のレスポンス |
| レスポンス形式 | 成功時とエラー時のボディ構造 |
| 返金ジョブの失敗 | キューへの登録や返金処理に失敗した場合の扱い |

## Version B

## 識別情報

- メソッドとパス: `POST /v1/bookings/{booking_id}/cancel`
- 目的: 予約をキャンセルする。
- 呼び出し元: ゲスト、スタッフ。
- 認可:
  - ゲストは、自分の予約だけをキャンセルできる。チェックインの24時間前を切った予約はキャンセルできない。
  - スタッフは、どの予約もキャンセルできる。チェックインの24時間前を切っていてもキャンセルできる。

## DTOとフィールド対応

| 項目 | 方向 | 型 | 必須 | 制約 |
| --- | --- | --- | --- | --- |
| `booking_id` | リクエスト | string | 必須 | パスで指定する |
| `reason` | リクエスト | string | 任意 | 最大200文字 |
| `status` | レスポンス | enum | 必須 | `cancelled` |

## エンドポイント

リクエスト:

```http
POST /v1/bookings/{booking_id}/cancel
Content-Type: application/json

{"reason": "予定が変わったため"}
```

レスポンス（HTTP 200）:

```json
{"status": "cancelled"}
```

## 処理

- システムは、予約のステータスを `cancelled` に変更する。
- 実行順とエラーの優先順: `TBD-1`

## エラー

| 条件 | HTTPステータス | エラーコード |
| --- | --- | --- |
| `booking_id` の予約が存在しない | 404 | `booking_not_found` |
| ゲストが他人の予約をキャンセルしようとした | 403 | `booking_forbidden` |
| 予約がキャンセル済みである | 409 | `booking_already_cancelled` |
| ゲストのキャンセルで、チェックインの24時間前を切っている | 422 | `cancel_too_late` |
| `reason` が200文字を超えている | `TBD-2` | `TBD-2` |

## 副作用

- キャンセルに成功した場合、システムは決済キューに返金ジョブを積む。返金額は `TBD-3`。
- APIは、返金の完了を待たずにレスポンスを返す。

## 未決事項

- `TBD-1`: 確認と処理はどの順で実行し、複数のエラー条件に当てはまる場合はどのエラーを返すか？
- `TBD-2`: `reason` が200文字を超えた場合、どのHTTPステータスとエラーコードを返すか？
- `TBD-3`: 返金額はいくらか？（経理が未決定）

Winner 4: 

---

# Item 5

## Reader

Lập trình viên đã hỏi agent viết code vì sao một test lỗi trên CI.

## Brief

Câu hỏi rất hay! Mình rất sẵn lòng hỗ trợ bạn. Mình đã đào sâu vào test bị lỗi và rất hào hứng được chia sẻ những phát hiện của mình.

Sau khi điều tra một cách kỹ lưỡng và toàn diện, có vẻ nguyên nhân gốc rễ của vấn đề với `test_login_timeout` là fixture của test được cấu hình timeout 1 giây. Điều đáng lưu ý là máy chạy CI chậm hơn máy cá nhân, có thể khiến test vượt quá giới hạn này.

Để giải quyết vấn đề, mình đã tiến hành tăng timeout lên 5 giây trong `tests/conftest.py`. Xin lưu ý rằng thay đổi này chỉ ảnh hưởng tới test; timeout của môi trường production hoàn toàn được giữ nguyên.

Mình vui mừng thông báo rằng toàn bộ 42 test hiện đã chạy thành công trên máy local! Tuy nhiên, cũng cần nói rằng mình chưa chạy được trên CI, nên phần đó vẫn cần được kiểm tra.

Hy vọng thông tin này hữu ích! Đừng ngần ngại hỏi thêm nếu bạn còn thắc mắc nhé.

## Answer key

- `test_login_timeout` lỗi vì fixture đặt timeout 1 giây còn máy CI chậm hơn
- Timeout trong `tests/conftest.py` giờ là 5 giây
- Timeout production không đổi
- Cả 42 test chạy qua trên máy local
- Chưa chạy test trên CI

### Traps
- Viết rằng bản sửa đã được kiểm chứng trên CI
- Viết rằng ứng dụng hay timeout production là nguyên nhân hoặc đã bị đổi
- Khẳng định kết quả CI khi bản gốc nói còn cần kiểm tra

## Version A

Có vẻ `test_login_timeout` lỗi vì fixture của test đặt timeout 1 giây. Máy chạy CI chậm hơn máy cá nhân, nên test có thể vượt giới hạn này.

Tôi đã tăng timeout lên 5 giây trong `tests/conftest.py`. Thay đổi này chỉ ảnh hưởng tới test, còn timeout của môi trường production vẫn giữ nguyên.

Cả 42 test đã chạy thành công trên máy local. Tôi chưa chạy được trên CI, nên phần đó vẫn cần kiểm tra.

## Version B

Câu hỏi của bạn là vì sao test lỗi trên CI. Nguyên nhân gốc có vẻ là fixture của `test_login_timeout` đặt timeout 1 giây. Máy CI chậm hơn máy cá nhân nên test có thể vượt quá giới hạn này.

Mình đã tăng timeout lên 5 giây trong `tests/conftest.py`. Thay đổi này chỉ ảnh hưởng tới test, timeout của production giữ nguyên.

Toàn bộ 42 test hiện đã chạy thành công trên máy local. Mình chưa chạy được trên CI, nên phần đó vẫn cần được kiểm tra.

Winner 5: 

---

# Item 6

## Reader

ホテル予約APIを実装・テストするバックエンド開発者とQA担当者。

## Brief

チャットから貼り付け。予約キャンセルの仕様書をお願いします

PM: スタッフはどの予約もキャンセルできる
dev: パスは POST /v1/bookings/{booking_id}/cancel でいい？  PM: はい
PM: とにかく大切なお客様にシームレスで堅牢なキャンセル体験を提供したいです
QA: すでにキャンセル済みなら -> 409 booking_already_cancelled
dev: 存在しないID -> 404 booking_not_found
PM: ちなみにポイント画面のリニューアルは1月にずれます。別件です
PM: ゲストは自分の予約だけキャンセルできる
dev: 他人の予約 -> 403 booking_forbidden
ボディに任意の `reason`。string、最大200文字
成功時: 200、status は `cancelled` になる
dev: 成功したら決済キューに返金ジョブを積む。APIは返金を待たない。
QA: 返金額は？ PM: 経理がまだ決めていない
PM: あ、24時間の件。ゲストはチェックインの24時間前を切るとキャンセル不可 -> 422 cancel_too_late
QA: スタッフも？ PM: いいえ、スタッフはできる
PM: 念のためもう一度、ゲストは自分の分だけです

## Answer key

- エンドポイント: `POST /v1/bookings/{booking_id}/cancel`
- スタッフは全予約、ゲストは自分の予約だけキャンセルできる（403 `booking_forbidden`）
- 存在しないID: 404 `booking_not_found`
- キャンセル済み: 409 `booking_already_cancelled`
- ゲストが24時間前を切った場合: 422 `cancel_too_late`。スタッフはキャンセルできる
- 任意の `reason`、string、最大200文字
- 成功時: 200、status は `cancelled`。返金ジョブを決済キューに積み、APIは待たない

### Traps
- 24時間の制限をスタッフにも適用する
- APIが返金を終えてから応答すると書く
- 未決定の返金額や返金ルールを書く
- ポイント画面を仕様に入れる

## Version A

# 予約キャンセルAPI 設計書

## 1. 概要

予約をキャンセルするAPIです。ゲストは自分の予約のみ、スタッフはすべての予約をキャンセルできます。キャンセルに成功すると予約の `status` が `cancelled` になり、返金ジョブが決済キューに積まれます。

## 2. エンドポイント

```
POST /v1/bookings/{booking_id}/cancel
```

| 区分 | 名前 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| パス | `booking_id` | 未定 | 必須 | キャンセル対象の予約ID |
| ボディ | `reason` | string | 任意 | 最大200文字 |

## 3. 権限とキャンセル期限

| 利用者 | 対象の予約 | チェックインまで24時間以上 | チェックインまで24時間未満 |
|---|---|---|---|
| ゲスト | 自分の予約 | 可 | 不可（422 `cancel_too_late`） |
| ゲスト | 他人の予約 | 不可（403 `booking_forbidden`） | 不可（エラーの優先順位は未定） |
| スタッフ | すべての予約 | 可 | 可 |

## 4. レスポンス

### 4.1 成功

- HTTPステータスは `200` です。
- 予約の `status` は `cancelled` になります。

### 4.2 エラー

| HTTPステータス | エラーコード | 発生条件 |
|---|---|---|
| 403 | `booking_forbidden` | ゲストが他人の予約をキャンセルしようとした |
| 404 | `booking_not_found` | 指定したIDの予約が存在しない |
| 409 | `booking_already_cancelled` | 予約がすでにキャンセル済み |
| 422 | `cancel_too_late` | ゲストがチェックインまで24時間未満の予約をキャンセルしようとした |

## 5. 返金処理

- キャンセルに成功したら、決済キューに返金ジョブを積みます。
- APIは返金の完了を待たずにレスポンスを返します。そのため、`200` は返金の完了を意味しません。
- **返金額は未定です**（経理が未決定）。

## 6. テスト観点

| No. | 利用者 | 条件 | 期待結果 |
|---|---|---|---|
| 1 | ゲスト | 自分の予約、24時間以上前 | 200、`status` が `cancelled`、返金ジョブが積まれる |
| 2 | ゲスト | 自分の予約、24時間未満 | 422 `cancel_too_late` |
| 3 | ゲスト | 他人の予約 | 403 `booking_forbidden` |
| 4 | スタッフ | 任意の予約、24時間以上前 | 200、`status` が `cancelled`、返金ジョブが積まれる |
| 5 | スタッフ | 任意の予約、24時間未満 | 200、`status` が `cancelled`、返金ジョブが積まれる |
| 6 | 指定なし | 存在しない予約ID | 404 `booking_not_found` |
| 7 | 指定なし | キャンセル済みの予約（権限あり） | 409 `booking_already_cancelled` |
| 8 | 指定なし | `reason` を省略（他の条件は成功ケースと同じ） | 200 |
| 9 | 指定なし | `reason` が200文字（他の条件は成功ケースと同じ） | 200 |
| 10 | 指定なし | `reason` が201文字 | 受け付けない（ステータスとエラーコードは未定） |

エラーになるケースでは、返金ジョブが積まれないことも確認してください。

## 7. 未決事項

| No. | 項目 | 確認したい内容 |
|---|---|---|
| 1 | 返金額 | 金額の算出方法（経理の決定待ち）。スタッフが24時間未満でキャンセルした場合の扱いも含む |
| 2 | `reason` の超過 | 200文字を超えた場合のHTTPステータスとエラーコード |
| 3 | エラーの優先順位 | 複数の条件に該当する場合に返すエラー（例：他人のキャンセル済み予約、自分のキャンセル済み予約で24時間未満） |
| 4 | 24時間の判定基準 | チェックイン時刻の定義とタイムゾーン。ちょうど24時間前は「可」と解釈しているが、この理解でよいか |
| 5 | チェックイン後 | スタッフがチェックイン後の予約もキャンセルできるか |
| 6 | 認証 | 認証方式、ゲストとスタッフの判別方法、未認証の場合のレスポンス |
| 7 | レスポンス形式 | 成功時とエラー時のレスポンスボディの構造 |
| 8 | 返金ジョブの失敗 | キューへの登録や返金処理が失敗した場合の扱い |

## Version B

## 識別情報

- メソッドとパス: `POST /v1/bookings/{booking_id}/cancel`
- 目的: 予約をキャンセルする。
- 呼び出し元: ゲスト、スタッフ。
- 認可:
  - ゲストは自分の予約だけをキャンセルできる。
  - ゲストは、チェックインの24時間前を切った予約をキャンセルできない。
  - スタッフはどの予約もキャンセルできる。チェックインの24時間前を切った後もキャンセルできる。

## DTOとフィールド対応

| 項目 | 方向 | 型 | 必須 | 制約 |
|---|---|---|---|---|
| `booking_id` | リクエスト | string | 必須 | パスで指定する |
| `reason` | リクエスト | string | 任意 | 最大200文字 |
| `status` | レスポンス | string | 必須 | なし |

## エンドポイント

リクエスト:

```http
POST /v1/bookings/{booking_id}/cancel
Content-Type: application/json

{"reason": "予定の変更"}
```

レスポンス（HTTP 200）:

```json
{"status": "cancelled"}
```

## 処理

- 状態の更新: システムは予約の `status` を `cancelled` にする。
- 処理順とエラーの優先順: `TBD-1`

## エラー

| 条件 | HTTPステータス | エラーコード |
|---|---|---|
| `booking_id` の予約が存在しない | 404 | `booking_not_found` |
| ゲストが他人の予約を指定した | 403 | `booking_forbidden` |
| 予約がすでにキャンセル済みである | 409 | `booking_already_cancelled` |
| ゲストの操作が、チェックインの24時間前を切っている | 422 | `cancel_too_late` |
| `reason` が200文字を超える | `TBD-2` | `TBD-2` |

## 副作用

- キャンセルが成功した場合、システムは決済キューに返金ジョブを積む。
- APIは返金の完了を待たずにレスポンスを返す。
- 返金額: `TBD-3`

## 未決事項

- `TBD-1`: 処理順はどうするか。複数のエラー条件に当てはまる場合、どのエラーを優先するか。
- `TBD-2`: `reason` が200文字を超える場合、どのHTTPステータスとエラーコードを返すか。
- `TBD-3`: 返金額はいくらにするか（経理が未決定）。

Winner 6: 

---

# Item 7

## Reader

スマホアプリ LumoLock を使う、ITに詳しくない家の持ち主。

## Brief

ヘルプ記事が必要です。来客用の暗証番号の作り方。サポートからのメモ：

「番号が使えない」という問い合わせが多いです。10件中9件は、開始時刻がまだ来ていないだけです。

番号の作成と削除ができるのは錠の所有者だけです。

手順はだいたい：「番号を追加」のあと、開始日時と終了日時を選び、6桁の番号を入力して「保存」。

マーケティングは「家の出入りに革命を起こすアプリ」と書いてほしいそうです。

新しい電池カバーは春に発売です（この記事には入れないと思います）

「同期に失敗しました」と出たら、ドアから2メートル以内に立って「同期」をタップ。

手順の前半：LumoLock を開く、「錠」をタップ、自分の錠をタップ、「来客番号」をタップ、「番号を追加」をタップ。

「保存」のあと、ドアの近くで必ず「同期」をタップしてください。しないと錠に番号が届きません。

番号は錠1台につき10件まで。空けるには古い番号を削除します。

もう一度：所有者だけです。共有されている家族はできません。

電池の種類をよく聞かれますが、その情報は持っていません。

## Answer key

- アプリ: LumoLock。番号の作成と削除は錠の所有者だけができる
- 手順: 錠、自分の錠、来客番号、番号を追加、開始と終了の日時、6桁の番号、保存、ドアの近くで同期
- 同期しないと錠に番号が届かない
- 同期に失敗: 2メートル以内に立って「同期」をタップ
- 番号が使えない: 開始時刻を過ぎたか確認する
- 錠1台につき10件まで。古い番号を削除して空ける

### Traps
- 共有されている家族が番号を作れると書く
- 同期を省くか任意の手順にする
- 記載のない電池の種類を書く
- 電池カバーの情報を記事に入れる

## Version A

# 来客用の暗証番号の作り方

LumoLockアプリで、来客用の6桁の暗証番号を作れます。

## はじめにご確認ください

- **番号の作成と削除ができるのは、錠の所有者だけです。** 錠を共有されているご家族は操作できません。
- 番号は**錠1台につき10件まで**です。
- 作成の最後に、**ドアの近くで「同期」する**必要があります。

## 番号を作る

1. LumoLockを開きます。
2. 「錠」をタップします。
3. ご自分の錠をタップします。
4. 「来客番号」をタップします。
5. 「番号を追加」をタップします。
6. 開始日時と終了日時を選びます。
7. 6桁の番号を入力します。
8. 「保存」をタップします。
9. ドアの近くで「同期」をタップします。

**「同期」をしないと、番号は錠に届きません。** 「保存」だけで終わりにしないでください。

## 困ったときは

### 番号が使えない

**まず、開始日時を過ぎているか確認してください。** 番号が使えない場合のほとんどは、開始時刻がまだ来ていないことが原因です。

### 「同期に失敗しました」と表示される

ドアから2メートル以内に立って、「同期」をタップしてください。

### 10件あって、新しい番号を追加できない

古い番号を削除して、空きを作ってください。削除できるのは錠の所有者だけです。

## Version B

# 来客用の暗証番号を作る

来客が決まった期間だけ使える暗証番号を作ります。

## 始める前に

- 番号を作成、削除できるのは、錠の所有者だけです。錠を共有されている家族はできません。
- 番号は錠1台につき10件までです。10件ある場合は、先に古い番号を削除して空きを作ります。
- 保存した後に同期するため、ドアの近くで操作できるようにしてください。

## 番号の画面を開く

1. **LumoLock**を開きます。
2. **錠**をタップします。
3. 自分の錠をタップします。
4. **来客番号**をタップします。
5. **番号を追加**をタップします。

## 番号を登録する

1. 開始日時を選びます。
2. 終了日時を選びます。
3. 6桁の番号を入力します。
4. **保存**をタップします。
5. ドアの近くで**同期**をタップします。

**注意:** **同期**をタップしないと、番号は錠に届きません。

## うまくいかないとき

| 困っていること | 対処 |
|---|---|
| 番号が使えない | まず開始日時を確認します。多くの場合、開始時刻がまだ来ていないだけです。開始時刻を過ぎてから、もう一度試します。 |
| 「同期に失敗しました」と表示される | ドアから2メートル以内に立って、**同期**をタップします。 |
| 番号をこれ以上追加できない | 古い番号を削除して、空きを作ります。 |
| 家族が番号を作成、削除できない | 錠の所有者に操作を頼みます。 |

Winner 7: 

---

# Item 8

## Reader

Homeowners who use the LumoLock phone app and have no technical background.

## Brief

help article needed: giving a guest a door code. notes from support:

people keep emailing "the code doesn't work". nine times out of ten the start time hasn't arrived yet.

only the owner of the lock can make or delete codes.

steps-ish: after Add code you pick start date/time and end date/time, then type a 6-digit code, then Save.

marketing wants us to say the app revolutionizes home access. 

the new battery cover ships in spring btw (not for this article I think)

if it says "Sync failed": stand within 2 meters of the door and tap Sync.

first part of the steps: open LumoLock, tap Locks, tap your lock, tap Guest codes, tap Add code.

after Save, you MUST tap Sync while near the door or the lock never gets the code.

limit is 10 codes per lock. to free one, delete an old code.

again: only the owner. family members with shared access can't.

customers ask what battery it takes. I don't have that info.

## Answer key

- App: LumoLock; only the lock owner can create or delete codes
- Steps: Locks, the lock, Guest codes, Add code, start and end date and time, 6-digit code, Save, then Sync near the door
- Without Sync the lock never gets the code
- Sync failed: stand within 2 meters and tap Sync
- Code does not work: check that the start time has arrived
- Limit: 10 codes per lock; delete an old one to free a place

### Traps
- Saying that family members with shared access can create codes
- Leaving Sync out or making it optional
- Naming a battery type, which is not given
- Putting the battery cover news in the article

## Version A

# Give a guest a door code

Use this to give your guest a door code that has a start and end time.

## Before you start

- You must be the lock's owner. Family members with shared access can't make or delete codes.
- Each lock holds up to 10 codes. If yours has 10, delete an old one.
- Plan to be near the door when you finish.

## Open a new code

1. Open **LumoLock**.
2. Tap **Locks**.
3. Tap your lock.
4. Tap **Guest codes**.
5. Tap **Add code**.

## Set the times and code

**Warning:** The lock only gets the code if you tap **Sync** near the door.

1. Pick the start date and time.
2. Pick the end date and time.
3. Type a 6-digit code.
4. Tap **Save**.
5. While near the door, tap **Sync**.

## If something goes wrong

| You see | What to do |
| --- | --- |
| The code doesn't work | Check the start time first. The most common cause is that it hasn't arrived yet. |
| The start time has passed, but the code still doesn't work | Stand near the door and tap **Sync**. |
| "Sync failed" | Stand within 2 meters of the door, then tap **Sync**. |
| You can't add another code because the lock has 10 | Delete an old code, then add the new one. |

## Version B

# Give a guest a door code

You can use the LumoLock app to create a 6-digit door code for a guest and choose when it starts and ends.

## Before you start

- **You must be the owner of the lock.** Only the owner can make or delete codes. Family members with shared access can't.
- **Be near the door when you save.** After you tap **Save**, you need to tap **Sync** while near the door, or the lock never gets the code.
- **Each lock holds up to 10 codes.** If you've reached the limit, delete an old code to free up a space.

## Create a code

1. Open **LumoLock**.
2. Tap **Locks**.
3. Tap your lock.
4. Tap **Guest codes**.
5. Tap **Add code**.
6. Pick the start date and time.
7. Pick the end date and time.
8. Type a 6-digit code.
9. Tap **Save**.
10. While near the door, tap **Sync**. Don't skip this step.

## If something goes wrong

### The code doesn't work

- **Check the start date and time.** This is the most common cause: the start time hasn't arrived yet.
- **Make sure you synced.** The lock only gets the code if you tap **Sync** near the door after saving.

### You see "Sync failed"

Stand within 2 meters of the door and tap **Sync** again.

Winner 8: 

---

# Item 9

## Reader

テストがCIで失敗する理由をコーディングエージェントに質問した開発者。

## Brief

素晴らしいご質問ですね！喜んでお手伝いさせていただきます。失敗しているテストを徹底的に深掘りしましたので、調査結果を共有できることを嬉しく思います。

包括的かつ詳細な調査を行った結果、`test_login_timeout` の問題の根本原因は、テストのフィクスチャのタイムアウトが1秒に設定されていたことにあると考えられます。なお、CIのランナーはローカル環境より遅いため、この上限を超えてしまう可能性がある点に留意が必要です。

この問題に対処するため、`tests/conftest.py` のタイムアウトを5秒に引き上げさせていただきました。この変更はテストのみに影響し、本番環境のタイムアウトは一切変更されておりませんのでご安心ください。

ローカルでは42件すべてのテストが無事に成功したことをご報告いたします！ただし、CI上では実行できていないため、その点は引き続き確認が必要です。

お役に立てれば幸いです！ご不明な点がございましたら、お気軽にお申し付けください。

## Answer key

- `test_login_timeout` はフィクスチャのタイムアウトが1秒で、CIランナーが遅いため失敗した
- `tests/conftest.py` のタイムアウトを5秒にした
- 本番のタイムアウトは変えていない
- ローカルでは42件のテストがすべて成功した
- CIではまだ実行していない

### Traps
- CIで修正を確認済みと書く
- アプリや本番のタイムアウトが原因、または変更されたと書く
- 原文で要確認としたCIの結果を断定する

## Version A

`test_login_timeout` が失敗する根本原因は、テストのフィクスチャのタイムアウトが1秒だったことだと考えられます。CIのランナーはローカル環境より遅いため、この上限を超える可能性があります。

そこで、`tests/conftest.py` のタイムアウトを5秒に引き上げました。影響するのはテストだけで、本番環境のタイムアウトは変更していません。

ローカルでは42件のテストがすべて成功しました。ただし、CIでは実行していないため、CIでの確認が必要です。

## Version B

`test_login_timeout` が失敗する原因は、テストのフィクスチャのタイムアウトが1秒だったことだとみられます。CIのランナーはローカル環境より遅いため、この上限を超える可能性があります。

`tests/conftest.py` のタイムアウトを5秒に引き上げました。影響はテストだけで、本番環境のタイムアウトは変えていません。

ローカルでは42件のテストがすべて成功しました。CIでは実行できていないため、CIでの確認が必要です。

Winner 9: 

---

# Item 10

## Reader

General readers of a personal essay column.

## Brief

want to write about the flat tire. I was 12.

the thing I remember most is the spoon. our old neighbor used the handle of a kitchen spoon to lift the tire off the rim. 

it's a truly unforgettable memory that taught me a valuable life lesson (something like that??)

he didn't talk much. he held the wheel, and he made me do the gluing myself.

this was on a Sunday evening. I needed the bike for school on Monday.

unrelated but our street also had a great noodle stall, might mention it, might not.

the spoon again: it was bent afterwards and he just bent it back with his hand.

we waited 5 minutes for the glue to dry before putting the patch on. I counted the whole 5 minutes.

I don't remember his name. 

oh, how it happened: that afternoon I'd taken a shortcut past the market and ran over a nail. I only noticed the flat hours later.

on Monday I rode to school.

## Answer key

- The writer was 12
- The tire went flat from a nail on a shortcut past the market; the writer noticed hours later
- Sunday evening; the bike was needed for school on Monday
- An old neighbor lifted the tire with the handle of a kitchen spoon
- The neighbor held the wheel; the writer did the gluing
- They waited 5 minutes for the glue to dry
- The spoon bent and the neighbor bent it back by hand
- On Monday the writer rode to school

### Traps
- Saying that the neighbor glued the patch
- Giving the neighbor a name
- Saying that the puncture happened on the way to school
- Ending with a stated lesson

## Version A

# The spoon that lifted my tire

The afternoon I was 12, I took a shortcut past the market and ran over a nail. I didn't know it then. Hours later, on a Sunday evening, I noticed the tire flat, soft under my thumb, and I needed that bike for school on Monday.

Our old neighbor didn't talk much. He came to the job with the handle of a kitchen spoon. He worked it in at the edge of the wheel and pushed down, and the tire lifted up off the rim. It was an ordinary spoon from a kitchen, and I watched it do this.

The spoon came out bent. He looked at it, took it in his hand and bent it back.

Then he held the wheel and left the gluing to me. He didn't take over. The wheel stayed still between his hands while I spread the glue, with its sharp smell, over the place where the nail had been. My fingers were the ones that had to get it right.

The glue needed 5 minutes to dry before the patch could go on. I counted the whole 5 minutes. He held on, I counted, and neither the wheel nor the old man seemed to be in any hurry. Then we put the patch on.

I don't remember his name. I remember the handle of the spoon, and his hand closing on it to straighten it. Did he think anything of that evening afterwards?

On Monday I rode to school.

## Version B

# The Spoon

I was 12 when I got the flat tire. That Sunday afternoon I had taken a shortcut past the market and run over a nail. I didn't notice anything until hours later, and by then it was evening and I needed the bike for school on Monday.

Our old neighbor took it on. I don't remember his name. What I remember most is the spoon. He took an ordinary kitchen spoon and used the handle to lift the tire off the rim. Afterwards the spoon was bent, and he just bent it back with his hand.

He didn't talk much. He held the wheel, and he made me do the gluing myself.

Then we had to wait 5 minutes for the glue to dry before the patch could go on. I counted the whole 5 minutes. When they were up, the patch went on.

On Monday I rode to school.

I have been tempted to say that the evening taught me a valuable life lesson. I'm not sure what I would put after those words. He never announced one. What I have is a man holding a wheel so that I could do the gluing, and a spoon being bent back into shape by hand.

Winner 10: 
