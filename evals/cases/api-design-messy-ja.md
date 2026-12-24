---
lang: ja
type: api-design
non_tech: false
---

# SIMULATED DATA

名前、数値、出来事はすべてこの評価のために作った。この日本語はネイティブの確認が必要（needs native review）。

## Audience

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

## Facts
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
