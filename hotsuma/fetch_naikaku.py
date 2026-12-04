#!/usr/bin/env python3
"""国立公文書館（内閣文庫）蔵『ホツマツタヱ』写本 12 冊の画像を IIIF から取得する。

使い方:
    python3 hotsuma/fetch_naikaku.py                 # 全 12 冊・幅 1600px
    python3 hotsuma/fetch_naikaku.py --vol 1 2       # 第 1・2 冊だけ
    python3 hotsuma/fetch_naikaku.py --width full    # 原寸（重い）
    python3 hotsuma/fetch_naikaku.py --list          # 冊ごとのコマ数だけ表示

保存先: hotsuma/data/naikaku/vol01/0001.jpg …（リポジトリには含めない）
画像の利用条件: 国立公文書館デジタルアーカイブ「データの二次利用」
https://www.digital.archives.go.jp/secondary-use  （出典の明記が必要）
標準ライブラリのみで動作。
"""
import argparse
import csv
import json
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
TSV = HERE / "sources_naikaku.tsv"
OUT = HERE / "data" / "naikaku"
UA = {"User-Agent": "hotsuma-research/0.1 (personal study)"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            print(f"  再試行 {i + 1}: {e}")
            time.sleep(2 ** i)


def volumes():
    with open(TSV, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def canvases(manifest_url):
    m = json.loads(get(manifest_url))
    # マニフェストの service は /api/content/item/… だが、外部からはこちらが 403 になることがある。
    # info.json が示す公開用の /api/content/pub/… を使う。
    return [c["images"][0]["resource"]["service"]["@id"].replace("/api/content/item/", "/api/content/pub/")
            for c in m["sequences"][0]["canvases"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vol", type=int, nargs="*", help="冊次（省略で全冊）")
    ap.add_argument("--width", default="1600", help="画像の幅(px) または full")
    ap.add_argument("--list", action="store_true", help="取得せずコマ数を表示")
    ap.add_argument("--wait", type=float, default=0.5, help="1 コマごとの待ち時間(秒)")
    a = ap.parse_args()

    size = "full" if a.width == "full" else f"{int(a.width)},"
    for v in volumes():
        n = int(v["冊次"])
        if a.vol and n not in a.vol:
            continue
        services = canvases(v["IIIFマニフェスト"])
        print(f"第{n}冊 {v['件名']}: {len(services)} コマ")
        if a.list:
            continue
        d = OUT / f"vol{n:02d}"
        d.mkdir(parents=True, exist_ok=True)
        for k, s in enumerate(services, 1):
            p = d / f"{k:04d}.jpg"
            if p.exists():
                continue
            p.write_bytes(get(f"{s}/full/{size}/0/default.jpg"))
            time.sleep(a.wait)
        print(f"  → {d}")


if __name__ == "__main__":
    main()
