# ホツマツタヱ 研究

ヲシテ（ホツマ文字）で書かれた五七調の叙事詩『ホツマツタヱ』（全 40 アヤ）を調べる。

| ファイル | 内容 |
|---|---|
| `notes/原文の入手先.md` | 第 1 回: 写本・影印本・Web 上の翻字の所在と、次の作業 |
| `notes/カナ読みの出どころと検証.md` | 第 2 回: カナ読みの出どころ（写本の朱の振り仮名・字の作り）と、上代の音韻との照合 |
| `notes/定家仮名遣との比較.md` | 第 3 回: オ/ヲ・エ/ヱ/ヘ・イ/ヰ/ヒ の書き分けを定家仮名遣・歴史的仮名遣と比べる |
| `notes/仮名文字遣とヲの意味.md` | 第 4 回: 行阿『仮名文字遣』との比較、ヲ の意味の偏り（全語）、安永より前の音義説 |
| `notes/音義説とヲの意味.md` | 第 5 回: 安永より前の いろは 音義説。慧眼『伊呂波音訓伝』（1772）の「を＝男・陽、お＝陰」説とホツマの ヲ の比較 |
| `notes/声母伝と問弁.md` | 第 6 回: 芝山広豊口伝『以呂波声母伝』の「オ＝陽・男」説、諦忍『以呂波問弁』、慧眼の語とホツマの比較 |
| `sources_naikaku.tsv` | 国立公文書館 内閣文庫本（207-0417, 12 冊）の冊ごとの URL・IIIF マニフェスト・コマ数 |
| `fetch_naikaku.py` | 内閣文庫本の画像を IIIF から取得（標準ライブラリのみ） |
| `fetch_mikai.py` | 翻字サイトから全 40 アヤの各行のカナを集める → `data/mikai_kana.json` |
| `teika_check.py` | 定家仮名遣・行阿『仮名文字遣』・歴史的仮名遣との比較 |
| `keigen_check.py` | 慧眼が「を」とする語をホツマがどう書くか |
| `wo_semantics.py` | 句の頭の ヲ/オ を語ごと・意味の分類ごとに数える |
| `phonology_check.py` | カナ読みを日本語の音韻史と照らす（音の数・ン・オ/ヲ・エ/ヱ・ハ行転呼） |

```sh
python3 hotsuma/fetch_mikai.py && python3 hotsuma/phonology_check.py   # 第 2 回の検査
python3 hotsuma/fetch_naikaku.py --list               # 冊ごとのコマ数
python3 hotsuma/fetch_naikaku.py --vol 1 --width 1600 # 第 1 冊を取得 → hotsuma/data/naikaku/vol01/
```

画像は `hotsuma/data/` に保存し、リポジトリには含めない。
出典: 国立公文書館デジタルアーカイブ「ホツマツタヱ」(207-0417) https://www.digital.archives.go.jp/file/1211894
