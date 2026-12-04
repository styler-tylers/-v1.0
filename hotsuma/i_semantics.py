#!/usr/bin/env python3
"""ホツマツタヱの イ/ヰ の書き分けを、語の種類ごとに数える（第 10 回）。

e_semantics.py（エ/ヱ）と同じく、5・7 の半句ごとに正規表現で語を拾う。
語の分類と歴史的仮名遣（定家以前の古い書き方）は筆者が付けた:
  A 歴史的に「ゐ」の語（居る・宮居・真名井・位）
  B 歴史的に「ひ」の語（装ひ・移ろひ）——ハ行転呼で イ/ヰ と読まれる
  C 数の「五」（五・五十・五百・五臓）——歴史的には「い」
  D 歴史的に「い」のふつうの語（今・伊勢・命・戦・岩・至る・稲・色・息・諱）

使い方:
    python3 hotsuma/i_semantics.py
"""
import json
import re
from collections import Counter
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent / "data" / "mikai_kana.json"

GROUPS = [
    ("A 歴史的に「ゐ」", [
        ("居る（に居て）", r"ニ([イヰ])(?:テ|ル$)"),
        ("宮居", r"ミヤ([イヰ])(?:オ|ニ|コ|$)"),
        ("真名井", r"マナ([イヰ])"),
        ("位", r"クラ([イヰ])(?:ノ|ニ|ナ|オ|シ|ヱ|ゾ|$)"),
    ]),
    ("B 歴史的に「ひ」", [
        ("装ひ", r"ヨソ([イヰ])"),
        ("移ろひ", r"ウツロ([イヰ])"),
    ]),
    ("C 数の「五」（歴史的に「い」）", [
        ("五（いつ）", r"([イヰ])ツ(?:ヨ|ナミ|マシ|イロ|ユビ|トモ|クミ|サキ|ヲヲ|カミ|カ(?:ノ|ニ|$)|キ(?:ニ|ハ|ミ))"),
        ("五十（いそ）", r"([イヰ])ソ(?:スス|スズ|ヨホ|ムヨ|トシ|ヰ|フ$|ヒ|ミトシ|ナナ|ニヱ|ヱ$)"),
        ("五百（いほ）", r"^([イヰ])モ(?:ツギ|ヤス|ソフ|ニ|ノ|アリ|ヨホ|ムソ|トセ|ヰ|キ|ハム)"),
        ("五臓（いくら）", r"([イヰ])クラ(?:ム|ニ|ノ|タ|ヤ)"),
    ]),
    ("D 歴史的に「い」のふつうの語", [
        ("今", r"^([イヰ])マ(?!ス)"),
        ("伊勢", r"^([イヰ])セ(?:ノ|ニ|ハ|$)"),
        ("命", r"([イヰ])ノチ"),
        ("戦", r"([イヰ])クサ"),
        ("岩", r"^([イヰ])ワ(?!ク)"),
        ("至る", r"([イヰ])タ(?:ル|リ|レ|ラ)"),
        ("稲", r"([イヰ])ネ(?:ノ|ヤ|モ|ミ|ナ|ア|ヨ|マ)"),
        ("色", r"([イヰ])ロ(?:ノ|ハ|カ|シ|ト|セ)"),
        ("息", r"([イヰ])キス"),
        ("諱", r"([イヰ])ミナ"),
    ]),
]


def main():
    d = json.load(open(DEFAULT, encoding="utf-8"))
    halves = [(n, h) for a in sorted(d) for n in sorted(d[a])
              for h in re.sub(r"[\s　]+", " ", d[a][n][0]).split(" ") if h]
    for gname, words in GROUPS:
        gt = Counter()
        print(f"\n== {gname}")
        for label, pat in words:
            c, ex = Counter(), {}
            for n, h in halves:
                for m in re.finditer(pat, h):
                    c[m.group(1)] += 1
                    ex.setdefault(m.group(1), f"{n} {h}")
            gt.update(c)
            print(f"  {label:<14} イ{c['イ']:>4} ヰ{c['ヰ']:>4}   " + " / ".join(ex[k] for k in "ヰイ" if k in ex))
        t = gt["イ"] + gt["ヰ"]
        print(f"  {'計':<14} イ{gt['イ']:>4} ヰ{gt['ヰ']:>4}   ヰの割合 {gt['ヰ'] / t:.0%}" if t else "")


if __name__ == "__main__":
    main()
