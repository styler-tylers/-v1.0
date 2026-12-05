#!/usr/bin/env python3
"""アヤごとに、ヲ/オ・エ/ヱ・イ/ヰ の書き分けの割合を出す（第 11 回）。

書き分けの規則（第 5〜10 回）がアヤによって変わるかを見る。
数えるもの（5・7 の半句ごと）:
  ヲ率   すべての ヲ/オ のうち ヲ の割合
  頭ヱ率 半句頭の エ/ヱ のうち ヱ の割合（規則: 語頭は ヱ）
  中ヱ率 半句頭以外の エ/ヱ のうち ヱ の割合
  ヰ率   すべての イ/ヰ のうち ヰ の割合
  五ヰ率 数の「五」（ヰツ・ヰソ・ヰモ の数詞）のうち ヰ の割合

使い方:
    python3 hotsuma/aya_profile.py
"""
import json
import re
from collections import Counter
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent / "data" / "mikai_kana.json"
FIVE = [r"([イヰ])ツ(?:ヨ|ナミ|マシ|イロ|ユビ|トモ|クミ|サキ|ヲヲ|カミ|カ(?:ノ|ニ|$)|キ(?:ニ|ハ|ミ))",
        r"([イヰ])ソ(?:スス|スズ|ヨホ|ムヨ|トシ|ヰ|フ$|ミトシ|ナナ|ニヱ|ヱ$|サチ|キネ|ギネ)",
        r"^([イヰ])モ(?:ツギ|ヤス|ソフ|ニ|ノ|アリ|ヨホ|ムソ|トセ|ヰ|キ|ハム)"]


def rate(a, b):
    return f"{b / (a + b):4.0%}" if a + b else "   -"


def main():
    d = json.load(open(DEFAULT, encoding="utf-8"))
    tot = {k: Counter() for k in ("o", "eh", "em", "i", "five")}
    print("アヤ  行数  ヲ率(n)     頭ヱ率(n)   中ヱ率(n)   ヰ率(n)     五ヰ率(n)")
    for a in sorted(d):
        c = {k: Counter() for k in tot}
        for n in d[a]:
            for h in re.sub(r"[\s　]+", " ", d[a][n][0]).split(" "):
                if not h:
                    continue
                c["o"].update(ch for ch in h if ch in "オヲ")
                c["i"].update(ch for ch in h if ch in "イヰ")
                for j, ch in enumerate(h):
                    if ch in "エヱ":
                        c["eh" if j == 0 else "em"][ch] += 1
                for p in FIVE:
                    c["five"].update(m.group(1) for m in re.finditer(p, h))
        for k in tot:
            tot[k].update(c[k])
        row = [f"{a}  {len(d[a]):4d}"]
        for k, (x, y) in [("o", "オヲ"), ("eh", "エヱ"), ("em", "エヱ"), ("i", "イヰ"), ("five", "イヰ")]:
            row.append(f"{rate(c[k][x], c[k][y])}({c[k][x] + c[k][y]:3d})")
        print("  ".join(row))
    row = ["計     "]
    for k, (x, y) in [("o", "オヲ"), ("eh", "エヱ"), ("em", "エヱ"), ("i", "イヰ"), ("five", "イヰ")]:
        row.append(f"{rate(tot[k][x], tot[k][y])}({tot[k][x] + tot[k][y]:4d})")
    print("  ".join(row))


if __name__ == "__main__":
    main()
