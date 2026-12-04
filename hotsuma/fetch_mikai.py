#!/usr/bin/env python3
"""朝倉未魁「超訳ホツマツタヱ」(http://hotsuma.anyone.jp/mikai/) の各行のカナ読みを集める。

サイトの各行は、ヲシテ（フォントで描いた画像）と、その alt 属性のカナからなる。
alt のカナを行番号（例 01-013）ごとに集め、hotsuma/data/mikai_kana.json に保存する。
（リポジトリには含めない。著作物なので研究用の手元の写しとして扱う）

使い方:
    python3 hotsuma/fetch_mikai.py            # 序（00）と 1〜40 アヤ（約 10 分）
    python3 hotsuma/fetch_mikai.py 01 02      # 指定したアヤだけ
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / "data" / "mikai_kana.json"
PAT = re.compile(r'(\d\d-\d{3})\s*</td>\s*<td class="oshite">\s*<img src="([^"]+)"\s*alt="([^"]*)"')


def fetch_aya(a):
    lines = {}
    for p in range(1, 80):
        url = f"http://hotsuma.anyone.jp/mikai/cat/yaku{a}/" + (f"page/{p}/" if p > 1 else "")
        try:
            t = urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001  ページの終わりは 404 になる
            break
        new = 0
        for n, src, alt in PAT.findall(t):
            if n not in lines:
                lines[n] = [alt, src]
                new += 1
        if not new:
            break
        time.sleep(0.3)
    return lines


def main():
    ayas = sys.argv[1:] or [f"{i:02d}" for i in range(41)]
    data = json.load(open(OUT, encoding="utf-8")) if OUT.exists() else {}
    for a in ayas:
        data[a] = fetch_aya(a)
        print(a, len(data[a]), "行")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("→", OUT)


if __name__ == "__main__":
    main()
