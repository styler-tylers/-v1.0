# 知覚の違い研究

一般とされる認知と、精神疾患とされる人の認知の違いを調べる研究。入口は `notes/MOC 知覚の違い研究.md`。

## スクリプト

| ファイル | 内容 | 使い方 |
|---|---|---|
| `precision_model.py` | 第 4 回 予測の重みモデル。4 つの課題の報告をつまみ 1〜3 個で再現できるか | `python3 perception/precision_model.py`（感度の確認は `--dprime 2`） |
| `fetch_texts.py` | 第 6 回 Projekt Gutenberg-DE から本文を取得し `data/` に保存（`data/` は git に入れない） | `python3 perception/fetch_texts.py` |
| `coherence.py` | 第 6 回 文章のつながり（Bedi ら 2015 の指標） | `python3 perception/coherence.py`（事後の確認は `--trim` `--lexical` `--no-target-training` `--chapters`） |

『狐憑病新論』の OCR の全文は NDL の次世代デジタルライブラリーの API から取得した:
`curl -s "https://lab.ndl.go.jp/dl/api/book/fulltext-json/759870" -o perception/data/kitsune_759870.json`

必要なもの: Python 3、numpy
