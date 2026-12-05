# 知覚の違い研究

一般とされる認知と、精神疾患とされる人の認知の違いを調べる研究。入口は `notes/MOC 知覚の違い研究.md`。

## スクリプト

| ファイル | 内容 | 使い方 |
|---|---|---|
| `precision_model.py` | 第 4 回 予測の重みモデル。4 つの課題の報告をつまみ 1〜3 個で再現できるか | `python3 perception/precision_model.py`（感度の確認は `--dprime 2`） |
| `fetch_texts.py` | 第 6 回 Projekt Gutenberg-DE から本文を取得し `data/` に保存（`data/` は git に入れない） | `python3 perception/fetch_texts.py` |
| `coherence.py` | 第 6 回 文章のつながり（Bedi ら 2015 の指標） | `python3 perception/coherence.py`（事後の確認は `--trim` `--lexical` `--no-target-training` `--chapters`） |
| `precision_model2.py` | 第 7 回 予測と感覚の確かさを分けたモデル（πs・πa・πh）。第 13 回 閾値が低い場合 | `python3 perception/precision_model2.py`（第 13 回は `--low-threshold`） |
| `uniformity.py` | 第 8 回 一様さは妄想に特有か（宗教・神秘の対照、参照の本だけの語のベクトル） | `python3 perception/uniformity.py` |
| `kitsune_cases.py` | 第 9 回 『狐憑病新論』の症例の表（`kitsune_cases.tsv`、113 例）の符号化と検定。第 12 回 遺伝と名づけ | `python3 perception/kitsune_cases.py`（第 12 回は `--r12`） |
| `memoir.py` | 第 14 回 危機の手記と同じ作家の対照（Strindberg、Nerval） | `python3 perception/memoir.py` |
| `precision_model3.py` | 第 16 回 判断の基準 b を加えたモデル（Powers 2017 と Benrimoh 2024） | `python3 perception/precision_model3.py` |
| `schreber_chapters.py` | 第 17 回 シュレーバーの体系の章・体験の章・本文だけ・付録 | `python3 perception/schreber_chapters.py` |
| `nietzsche.py` | 第 20 回 ニーチェの最後の年（Ecce Homo と善悪の彼岸） | `python3 perception/nietzsche.py` |
| `systematic.py` | 第 22 回 体系を持つ書き手の対照（Fichte・Stirner・Schleiermacher・Hegel） | `python3 perception/systematic.py` |
| `uniformity2.py` | 第 11 回 声の体験の文章と主題の語 | `python3 perception/uniformity2.py`（事後の確かめは `--weighted`） |

『狐憑病新論』の OCR の全文は NDL の次世代デジタルライブラリーの API から取得した:
`curl -s "https://lab.ndl.go.jp/dl/api/book/fulltext-json/759870" -o perception/data/kitsune_759870.json`

`kitsune_cases.tsv` は原本の画像（IIIF: `https://dl.ndl.go.jp/api/iiif/759870/R00000NN/full/full/0/default.jpg`、NN = 73〜81）から目で起こした。患者の姓は起こしていない。

必要なもの: Python 3、numpy
