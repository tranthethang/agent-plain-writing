# カスタマイズ

- **プロジェクト設定。** `shared/templates/PLAIN-WRITING.example.md` を、プロジェクトのルートに `PLAIN-WRITING.md` としてコピーします。スクリプトは現在のフォルダから親フォルダへ順にこのファイルを探し、`.git` があるフォルダで探索を止めます。`default_lang`、`default_type`、文体、追加の用語、追加の禁止表現、上限を設定できます。スクリプトは ` ```plain-writing ` で囲んだ JSON ブロックを読み（未知の項目、タイプ、上限は終了コード `2`）、AI は Markdown の節を読みます。
- **編集するのは `shared/` だけです。** 編集したら `python3 scripts/sync_shared.py` を実行してサブスキルを作り直します。生成された `SKILL.md` や `skills/` 内のコピーは編集しません。`git config core.hooksPath .githooks` を一度実行しておくと、`pre-commit` フックが、それらが古いままのコミットを止めます。
- **自分のサンプル。** 各 `examples/*.md` の末尾に「Your own samples」の節があります。AI が下手に書いた文と、あなたの書き直しを貼ってください。自分で書いたサンプルは、AI が書いたサンプルより価値があります。
- **禁止表現。** 同じ言語フォルダの `banned.txt` と `banned-guide.md` の両方に追加します。`[tech-blog,essay]` のような見出しは、複数のタイプで 1 つの禁止リストを共有します。
- **上限。** `profile.json` を編集します。`tech-blog` の文の上限を変えたら、`README.md` と [03-checker](03-checker.ja.md) の単位の表も更新します。
- **新しい言語。** `languages/<code>/` を作り、`profile.json`、`profile.md`、`banned.txt`、`banned-guide.md`、`terms.txt`、`examples/` を置きます。スクリプトが対応する単位は `syllable`、`word`、`char` の 3 つです。`shared/skill-core.md`、`README.md`、このドキュメントも更新します。`AGENTS.md` を参照してください。

次へ：[05-evals](05-evals.ja.md)。
