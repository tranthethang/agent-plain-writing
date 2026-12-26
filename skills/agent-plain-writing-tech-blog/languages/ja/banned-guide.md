# Banned phrases and what to use instead (Japanese)

The machine-readable list is `banned.txt` in this folder. This file explains the replacements. When you add a phrase in one place, add it in the other.

The agent reads this file, not `banned.txt`. Each table heading names the document types it covers. *(warn)* marks a phrase that the checker reports as a warning, not a violation.

## Padding and "AI voice" (all types)

| Phrase | Use instead | Example |
|---|---|---|
| することができる / することができます | 〜できる / 〜できます | 「送信することができます」→「送信できます」 |
| 〜を行う / 〜を行います / を行った | the verb itself | 「確認を行う」→「確認する」 |
| 〜において *(warn)* | 〜で | 「本システムにおいて」→「本システムで」 |
| 〜に関して *(warn)* | 〜について | |
| させていただ(く) | 〜します (use it only when the situation truly needs humility) | 「報告させていただきます」→「報告します」 |
| 非常に、大変 *(warn: 大変)* | delete, or use a number from the source | |
| 画期的、革新的、包括的、強力な *(warn, pending native review)*、シームレス | say what it does. Use a number only when it comes from the source; otherwise use a visible detail, or delete the word | 「強力なツール」→「1秒に1万行を処理できるツール」(only if the source gives this number) |
| ブリーフ、依頼文、素材には書かれて、素材に記載 | state the fact; in a spec, write it as an open question; otherwise delete the point. The reader never saw the brief | 「素材には書かれていないが」→ (delete) |
| 重要な役割を果たします, 鍵となります, 欠かせない *(warn, pending native review)* | state the concrete role or effect | |
| 圧倒的, 飛躍的 *(warn, pending native review)* | delete, or use a number from the source | |
| 現代社会において *(warn, pending native review)* | delete; open with a concrete event | |
| いかがでしたか, まとめると, について解説します, を見ていきましょう *(warn, pending native review)* | delete; start or end directly on the content | |
| 単なる, もちろんです, 素晴らしい質問 *(warn, pending native review)* | delete the filler | |
| だけでなく *(warn, pending native review)* | split into two sentences | |
| と考えられます, かもしれません *(warn, pending native review)* | state the fact or mark the gap directly | |

## Vague words in API design

| Word | Use instead |
|---|---|
| 適切、適宜 | the exact condition |
| 必要に応じて | the exact condition, or an open question in a spec |
| 等、など | list everything, or point to an appendix |
| 迅速、容易に | a number from the source (ms, number of steps). If the source has none: a visible detail, an open question in a spec, or delete the word |
| 柔軟 | what can be configured, and how |
| 効率的、安全に *(warn, pending native review)* | a measurable criterion |

## Words common in user guides

| Word | Use instead |
|---|---|
| 実施、〜を行う | a concrete verb: タップする、選ぶ、入力する |
| 設定を行う | 設定する |

## Phrases of tech-blog and essay

| Phrase | Use instead |
|---|---|
| この記事を書いた | open with the event or conclusion directly |
| 学んだこと：, 注意点： | weave the point into the paragraph, no label |
| と言えるでしょう / と言えます / ではないでしょうか | state the claim, or state the evidence (「重要と言えるでしょう」→ say why it matters) |

## Report labels (any line outside code blocks)

| Label | Use instead |
|---|---|
| 結果:, 結果：, 推測したこと:, 推測したこと：, 仮定:, 仮定： | (delete from the document). Put the report outside it, or leave it out when there is no other place |

## General rules

- The checker does not match phrases inside quotes (`"…"`, `“…”`, 「…」, 『…』) on one line. In `user-guide` it also skips bold text, such as screen labels.
- A banned phrase may stay when it is a **direct quote**, a proper name or a fixed label on a screen.
- Banning a phrase does not ban the idea. 「システムは速い」is still needed. Give a number only when the source has one. Otherwise state a visible detail, write an open question in a spec, or delete the word.
- 「など」 is legitimate in casual text. It is flagged only in API design, where it hides an incomplete list.
