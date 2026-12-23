# API設計書: 投稿の作成

## 概要
1件の投稿を作成するエンドポイントの設計。

- **エンドポイント**: `POST /wp/v2/posts`
- **対象読者**: ブログAPIを実装・テストするバックエンド開発者とQA担当者
- **情報源**: WordPress REST APIの投稿リファレンス、エンドポイント「Create a Post」（項目名と許可される値を除き、規則は模擬）

---

## パラメータ・項目一覧

| 項目名 | 説明 | 許可される値 / 仕様 | 既定値 |
| :--- | :--- | :--- | :--- |
| `title` | 投稿のタイトル。 | 最大長は情報源にないため `TBD`。 | - |
| `content` | 投稿の本文。 | - | - |
| `status` | 投稿の公開状態。 | `publish`、`future`、`draft`、`pending`、`private` | `draft` |
| `date` | 日時。 | `status` が `future` の場合に使用。 | - |
| `slug` | 投稿に固有のURLの部分。 | 指定がない場合、システムが `title` から作成。 | - |
| `categories` | カテゴリIDの一覧(整数)。 | 各IDが存在している必要がある。 | - |

---

## ビジネスルール

1. **権限（ロール）確認**
   - ロール `editor` と `author` のみが投稿を作成可能。
   - それ以外のロールの場合は HTTP 403（エラーコード: `rest_cannot_create`）を返す。
2. **必須項目チェック**
   - `title` か `content` のどちらかが必要。
   - 両方とも存在しない場合は HTTP 400（エラーコード: `rest_empty_post`）を返す。
3. **公開ステータス（`status`）**
   - 許可される値: `publish`、`future`、`draft`、`pending`、`private`。既定値は `draft`。
   - `status` を `publish` に設定できるのは `editor` のみ。
   - `author` が `publish` を送信した場合は HTTP 403（エラーコード: `rest_cannot_publish`）を返す。
4. **予約投稿（`status` = `future`）**
   - `status` が `future` の場合、`date` は現在時刻より後でなければならない。
   - 現在時刻より後でない場合は HTTP 400（エラーコード: `rest_invalid_date`）を返す。
5. **スラッグ（`slug`）の自動生成および重複対応**
   - `slug` の指定がない場合、システムは `title` から作る。
   - 同じスラッグがすでに存在する場合は、数字の接尾辞を付ける。
6. **カテゴリ（`categories`）の存在確認**
   - `categories` に指定された各IDは、システム上に存在しなければならない。
   - 存在しないIDが含まれる場合は HTTP 400（エラーコード: `rest_invalid_term`）を返す。

---

## レスポンス仕様

### 成功時
- **HTTPステータス**: `201 Created`
- **レスポンス内容**: 保存した投稿を返す。

### エラー時
| HTTPステータス | エラーコード | 発生条件 |
| :--- | :--- | :--- |
| `400 Bad Request` | `rest_empty_post` | `title` と `content` が両方ない場合 |
| `400 Bad Request` | `rest_invalid_date` | `status` が `future` のとき、`date` が現在時刻より後でない場合 |
| `400 Bad Request` | `rest_invalid_term` | `categories` に存在しないIDが含まれる場合 |
| `403 Forbidden` | `rest_cannot_create` | ロールが `editor`、`author` 以外の場合 |
| `403 Forbidden` | `rest_cannot_publish` | ロールが `author` のユーザーが `status` に `publish` を指定した場合 |

---

## 用語集 (Glossary)

- **`title`**: 投稿のタイトル。
- **`content`**: 投稿の本文。
- **`status`**: 投稿の公開状態。
- **`slug`**: 投稿に固有のURLの部分。
- **`categories`**: カテゴリIDの一覧(整数)。
