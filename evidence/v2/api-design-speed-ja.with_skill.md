## 識別情報

- メソッドとパス: `GET /v1/orders/{order_id}`
- 目的: 注文を1件読み取る。
- 認可: ロール `owner` と `support` のみ。それ以外のロールは読み取れない。
- 応答時間: APIは `TBD-1` 以内に応答しなければならない。

## DTOとフィールド対応

| 項目 | 方向 | 型 | 必須 | 制約 |
| --- | --- | --- | --- | --- |
| `order_id` | リクエスト | uuid | 必須 | パスパラメータ |
| `order_id` | レスポンス | uuid | 必須 | なし |
| `status` | レスポンス | enum | 必須 | `pending`、`paid`、`shipped`、`cancelled` |

## エンドポイント

リクエスト:

```http
GET /v1/orders/550e8400-e29b-41d4-a716-446655440000
```

レスポンス（HTTP 200）:

```json
{"order_id": "550e8400-e29b-41d4-a716-446655440000", "status": "paid"}
```

## 処理

- 読み取り: 指定された `order_id` の注文を1件取得する。
- 処理順・エラーの優先順: `TBD-2`

## エラー

| 条件 | HTTP | コード |
| --- | --- | --- |
| 呼び出し元のロールが `owner` および `support` 以外である | 403 | `order_forbidden` |
| `order_id` が uuid ではない | 400 | `order_invalid_id` |
| 指定された `order_id` の注文が存在しない | 404 | `order_not_found` |

## 副作用

なし

## 未決事項

- `TBD-1`: 応答時間の上限（例: P95の目標値）はいくらか？
- `TBD-2`: 処理順とエラーの優先順は？
