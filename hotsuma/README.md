# ホツマツタヱ 研究

ヲシテ（ホツマ文字）で書かれた五七調の叙事詩『ホツマツタヱ』（全 40 アヤ）を調べる。

| ファイル | 内容 |
|---|---|
| `notes/原文の入手先.md` | 第 1 回: 写本・影印本・Web 上の翻字の所在と、次の作業 |
| `sources_naikaku.tsv` | 国立公文書館 内閣文庫本（207-0417, 12 冊）の冊ごとの URL・IIIF マニフェスト・コマ数 |
| `fetch_naikaku.py` | 内閣文庫本の画像を IIIF から取得（標準ライブラリのみ） |

```sh
python3 hotsuma/fetch_naikaku.py --list               # 冊ごとのコマ数
python3 hotsuma/fetch_naikaku.py --vol 1 --width 1600 # 第 1 冊を取得 → hotsuma/data/naikaku/vol01/
```

画像は `hotsuma/data/` に保存し、リポジトリには含めない。
出典: 国立公文書館デジタルアーカイブ「ホツマツタヱ」(207-0417) https://www.digital.archives.go.jp/file/1211894
