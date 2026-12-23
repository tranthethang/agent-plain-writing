## 識別情報

- メソッドとパス: `GET /v1/orders/{order_id}`
- 目的: 1件の注文を読み取る。記載の規則はすべて模擬である。
- 認可: ロール `owner` と `support` のみ。
- 応答時間: システムは `TBD-1` 以内に応答しなければならない。

## DTOとフィールド対応

| 項目 | 方向 | 型 | 必須 | 制約 |
|---|---|---|---|---|
| `order_id` | リクエスト | uuid | 必須 | パスパラメータ |
| `order_id` | レスポンス | uuid | なし | なし |
| `status` | レスポンス | string | なし | `pending`、`paid`、`shipped`、`cancelled` のいずれか |

## エンドポイント

リクエスト:

```http
GET /v1/orders/550e8400-e29b-41d4-a716-446655440000
```

レスポンス。ステータス200:

```json
{
  "order_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending"
}
```

## 処理

- 実行順とエラーの優先順: `TBD-2`。

## エラー

| HTTP | コード | 条件 |
|---|---|---|
| 400 | `order_invalid_id` | `order_id` が uuid でない |
| 403 | `order_forbidden` | 呼び出し元のロールが `owner` と `support` 以外である |
| 404 | `order_not_found` | 指定された `order_id` の注文がない |

## 副作用

なし

## 未決事項

- `TBD-1`: 応答時間の上限はいくらか。
- `TBD-2`: 処理順とエラーの優先順はどれか。
