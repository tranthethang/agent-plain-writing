## 識別情報

- メソッドとパス: `POST /wp/v2/posts`
- 目的: 投稿を1件作成する。
- 認可: 投稿を作成できるのはロール `editor` と `author` のみ。`status` に `publish` を指定できるのはロール `editor` のみ。

## DTOとフィールド対応

| 項目 | 方向 | 型 | 必須 | 制約 |
|---|---|---|---|---|
| `title` | リクエスト | string | 条件付き（`content` がない場合） | 最大長は `TBD-1` |
| `content` | リクエスト | string | 条件付き（`title` がない場合） | なし |
| `status` | リクエスト | enum | 任意 | `publish`、`future`、`draft`、`pending`、`private` のいずれか |
| `date` | リクエスト | datetime | 条件付き（`status` が `future` の場合） | `status` が `future` のとき現在時刻より後 |
| `slug` | リクエスト | string | 任意 | なし |
| `categories` | リクエスト | integer[] | 任意 | 各IDが存在すること |
| 保存した投稿 | レスポンス | `TBD-2` | なし | なし |

## エンドポイント

リクエスト:

```json
{
  "title": "記事の例",
  "content": "本文の例。",
  "status": "draft",
  "slug": "sample-post",
  "categories": [1, 2]
}
```

成功レスポンス: HTTP 201。

## 処理

- 既定値: `status` がない場合、`draft` を使う。
- 生成値: `slug` がない場合、システムは `title` から `slug` を作る。同じ `slug` がすでにある場合は、数字の接尾辞を付ける。
- 空の入力: `slug` と `title` の両方がない場合の `slug` の決め方は `TBD-3`。
- 処理順とエラーの優先順: `TBD-4`。

## エラー

| HTTP | コード | 条件 |
|---|---|---|
| 403 | `rest_cannot_create` | 呼び出し元のロールが `editor` でも `author` でもない |
| 400 | `rest_empty_post` | `title` と `content` の両方がない |
| 403 | `rest_cannot_publish` | 呼び出し元のロールが `author` で、`status` が `publish` である |
| 400 | `rest_invalid_date` | `status` が `future` で、`date` が現在時刻より後でない |
| 400 | `rest_invalid_term` | `categories` に存在しないIDが含まれる |
| `TBD-5` | `TBD-5` | `status` が `publish`、`future`、`draft`、`pending`、`private` のいずれでもない |

## 副作用

なし

## 未決事項

- `TBD-1`: `title` の最大長は何か?
- `TBD-2`: 成功レスポンスの投稿に含まれる項目は何か?
- `TBD-3`: `slug` と `title` の両方がない場合、システムは `slug` をどのように決めるか?
- `TBD-4`: 確認の処理順とエラーの優先順は何か?
- `TBD-5`: `status` が許可された5つの値以外である場合、システムはどのHTTPステータスとエラーコードを返すか?
