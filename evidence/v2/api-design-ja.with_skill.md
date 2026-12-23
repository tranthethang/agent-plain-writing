## 識別情報

- メソッドとパス: `POST /wp/v2/posts`
- 目的: 投稿を1件作成する。
- 認可: ロール `editor` と `author` のみが投稿を作成できる。`status` を `publish` にできるのはロール `editor` のみである。

## DTOとフィールド対応

| 項目 | 方向 | 型 | 必須 | 制約 |
| --- | --- | --- | --- | --- |
| `title` | リクエスト | string | 条件付き（`content` がない場合） | 最大長は `TBD-1` |
| `content` | リクエスト | string | 条件付き（`title` がない場合） | なし |
| `status` | リクエスト | enum | 任意 | `publish`、`future`、`draft`、`pending`、`private` のいずれか |
| `date` | リクエスト | `TBD-2` | 条件付き（`status` が `future` の場合） | 現在時刻より後であること |
| `slug` | リクエスト | string | 任意 | なし |
| `categories` | リクエスト | array<integer> | 任意 | 各IDが存在すること |
| 保存した投稿 | レスポンス | `TBD-3` | 該当なし | なし |

## エンドポイント

リクエスト:

```json
{
  "title": "Sample Post",
  "content": "Post body.",
  "status": "draft",
  "slug": "sample-post",
  "categories": [1, 2]
}
```

レスポンス、HTTP 201: 保存した投稿（`TBD-3`）

## 処理

- 既定値: `status` がない場合、`draft` を設定する。
- 生成: `slug` がない場合、`title` から作成する（`title` もない場合は `TBD-6`）。同じスラッグがすでにある場合は、数字の接尾辞を付ける。
- 処理順とエラーの優先順: `TBD-4`

## エラー

| 条件 | HTTP | エラーコード |
| --- | --- | --- |
| 呼び出し元のロールが `editor` でも `author` でもない | 403 | `rest_cannot_create` |
| `title` と `content` の両方がない | 400 | `rest_empty_post` |
| `status` に許可された値以外を送る | `TBD-5` | `TBD-5` |
| ロール `author` が `status` に `publish` を送る | 403 | `rest_cannot_publish` |
| `status` が `future` で、`date` が現在時刻以前である | 400 | `rest_invalid_date` |
| `categories` に存在しないIDが含まれる | 400 | `rest_invalid_term` |

## 副作用

なし

## 未決事項

- `TBD-1`: `title` の最大長は何文字か？
- `TBD-2`: `date` の型と形式（タイムゾーンの扱いを含む）は何か？
- `TBD-3`: 成功レスポンスで返す、保存した投稿の項目と型は何か？
- `TBD-4`: 処理の実行順と、複数の確認が失敗した場合のエラーの優先順は何か？
- `TBD-5`: `status` に許可された値以外が送られた場合、どのHTTPステータスとエラーコードを返すか？
- `TBD-6`: `slug` と `title` の両方がない場合、`slug` をどう生成するか？
