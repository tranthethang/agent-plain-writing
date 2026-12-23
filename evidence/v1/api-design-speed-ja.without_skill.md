# 注文API設計書: 1件の注文取得

## 対象読者
注文APIを実装・テストするバックエンド開発者とQA担当者。

## 概要
1件の注文を読み取る `GET /v1/orders/{order_id}` の設計。※以下の規則はすべて模擬です。

## 用語集
- `order_id`: 注文のID(uuid)。
- `status`: 注文の状態。

## エンドポイント仕様

- **メソッド**: `GET`
- **パス**: `/v1/orders/{order_id}`

### ビジネスルール
- **権限**: 注文を読み取れるロールは `owner` と `support` のみ。それ以外のロールは HTTP 403(`order_forbidden`)を受け取る。
- **入力検証**: `order_id` が uuid でないとき、APIは HTTP 400(`order_invalid_id`)を返す。
- **リソース存在確認**: そのIDの注文がないとき、APIは HTTP 404(`order_not_found`)を返す。
- **性能**: APIは高速に応答する。
- **レスポンス項目**: レスポンスには `order_id` と `status` が入る。`status` は `pending`、`paid`、`shipped`、`cancelled` のいずれか。
- **成功時の動作**: 成功時、APIは HTTP 200 と注文を返す。

### レスポンス一覧

- **HTTP 200**
  - 条件: 成功時
  - 内容: 注文（`order_id` と `status` が入る。`status` は `pending`、`paid`、`shipped`、`cancelled` のいずれか）
- **HTTP 400**
  - 条件: `order_id` が uuid でないとき
  - エラー: `order_invalid_id`
- **HTTP 403**
  - 条件: ロールが `owner`、`support` 以外のとき
  - エラー: `order_forbidden`
- **HTTP 404**
  - 条件: そのIDの注文がないとき
  - エラー: `order_not_found`
