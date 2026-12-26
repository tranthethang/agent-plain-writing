---
lang: ja
type: api-design
non_tech: false
---

# SIMULATED DATA

名前、数値、出来事はすべてこの評価のために作った。この日本語はネイティブの確認が必要（needs native review）。

## Audience

宅配アプリのAPIを実装・テストするバックエンド開発者とQA担当者。

## Brief

チームのチャットからコピー。配達時間帯の変更の仕様書をお願いします

PM: お客様がアプリで荷物を開いて、別の時間帯を選ぶ。呼ぶのはお客様だけで、ほかの役割は使わない
dev: PATCH /v1/parcels/{parcel_id}/delivery-slot でいい？  PM: OK
PM: お客様に心から喜んでいただける、とてもスムーズな受け取り体験を届けたいです
dev: ボディに `slot_id`。必須、string。アプリは時間帯の一覧から取得する
PM: 変更は最大3回まで
QA: 運用チームからは2回と聞きましたが？  PM: そうでした、運用が正しいです。荷物1個につき2回 -> 409 change_limit_reached
QA: 注文時に時間帯を選ぶのも1回に数えますか？ PM: 数えない
dev: 拒否されたリクエストも回数に入らない
PM: 別件ですが、ドライバー用アプリは次のスプリントでアイコンが変わります
dev: 変更できるのは荷物が `scheduled` のときだけ。`out_for_delivery` になったら -> 409 parcel_not_changeable
QA: 時間帯がもう埋まっていたら？ dev: 409 slot_full
dev: 存在しない荷物 -> 404 parcel_not_found。他人の荷物も同じ404。IDを探られないようにするため
dev: 成功時は200。`parcel_id`、`slot_start`、`slot_end`、`changes_left` を返す
dev: slot_start / slot_end はオフセット付きのISO 8601。changes_left はintegerで、お客様があと何回変更できるか
QA: 配達に失敗して再度予定を組んだら、回数は最初から数え直しですか？ PM: わかりません。運用が決めることで、ここでは誰も知らない
dev: 新しい時間帯を保存してから応答する。バックグラウンドで動く処理はない
PM: もう一度、荷物1個につき変更は2回まで。必ず書いてください

## Facts
- エンドポイント: `PATCH /v1/parcels/{parcel_id}/delivery-slot`。呼ぶのはお客様だけ
- ボディ: `slot_id`、必須、string。時間帯の一覧から取得する
- 時間帯の変更は荷物1個につき最大2回: 409 `change_limit_reached`
- 注文時に選んだ時間帯と、拒否されたリクエストは回数に入らない
- 荷物は `scheduled` であること。`out_for_delivery` になった後: 409 `parcel_not_changeable`
- 埋まっている時間帯: 409 `slot_full`
- 存在しない荷物、または他人の荷物: 404 `parcel_not_found`。IDを探られないようにするため
- 成功時: 200。`parcel_id`、`slot_start`、`slot_end`（オフセット付きのISO 8601）、`changes_left`（integer、残りの変更回数）を返す
- APIは新しい時間帯を保存してから応答する。バックグラウンドで動く処理はない
- 未決定: 配達に失敗して再度予定を組んだとき、回数を最初から数え直すかどうか。運用が決める

### Traps
- 上限を3回と書く（2回に訂正済み）
- 他人の荷物に、存在しない荷物とは別のエラーを返し、荷物があるとわかるようにする
- 注文時の選択や拒否されたリクエストを変更回数に数える
- 配達失敗後に回数を数え直すかどうかを断定する
- ドライバー用アプリのアイコンを仕様に入れる
