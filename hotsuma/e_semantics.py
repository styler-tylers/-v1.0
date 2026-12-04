#!/usr/bin/env python3
"""ホツマツタヱの エ/ヱ の書き分けを、語の種類ごとに数える（第 9 回）。

ヲ/オ（wo_semantics.py）と同じく、5・7 の半句ごとに正規表現で語を拾う。
語の分類は筆者の仮説による:
  A 半句頭の E（語頭）
  B 語の頭の E（得る・植う・据う・重・笑む・会・枝）
  C 尊い行いの下二段動詞（教ふ・伝ふ・称ふ）
  D ふつうの下二段動詞（答ふ・給ふ・替ふ/帰る/返す・迎ふ・数ふ・譬ふ・思ふ・仕ふ・考ふ・違ふ・揃ふ・備ふ・添ふ）
  E 名詞・助詞（故・前・末・上・古）

使い方:
    python3 hotsuma/e_semantics.py
"""
import json
import re
from collections import Counter
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent / "data" / "mikai_kana.json"

GROUPS = [
    ("A 半句頭", [("（すべて）", r"^([エヱ])")]),
    ("B 語の頭の E", [
        ("得（う）", r"(?:チオ|カラ)([エヱ])(?:テ|ン|ズ|ル)"),
        ("植う", r"(?<!ミ)ウ([エヱ])(?:テ|ル|ン|オ|シ)"),
        ("据う", r"ニス([エヱ])"),
        ("重（へ）", r"(?:ヤ|フタ|モモ|ヒト)([エヱ])(?:ガキ|ノ|ハ|オ|ソ|ア|フ|ム|タ|$)"),
        ("笑む", r"(?:キミ|ニコ|ヲヲキミ)([エヱ])ミ"),
        ("会（ゑ）", r"ナメ([エヱ])"),
        ("枝", r"([エヱ])ダ"),
    ]),
    ("C 尊い行いの下二段", [
        ("教ふ", r"[オヲ]シ([エヱ])"),
        ("伝ふ", r"ツタ([エヱ])"),
        ("称ふ", r"タタ([エヱ])"),
    ]),
    ("D ふつうの下二段", [
        ("答ふ", r"コタ([エヱ])"),
        ("給ふ", r"タマ([エヱ])(?:バ|ハ|テ|$|ド|ル|ヨ)"),
        ("替ふ・帰る・返す", r"(?<![タツサ])カ([エヱ])(?:ル|リ|レ|ラ|シ|サ|ス|セ|テ)"),
        ("迎ふ", r"ムカ([エヱ])"),
        ("数ふ", r"カゾ([エヱ])"),
        ("譬ふ", r"タト([エヱ])"),
        ("思ふ（オモエ）", r"オモ([エヱ])"),
        ("仕ふ", r"ツカ([エヱ])"),
        ("考ふ", r"カンガ([エヱ])"),
        ("違ふ", r"タガ([エヱ])"),
        ("揃ふ", r"ソロ([エヱ])"),
        ("備ふ・添ふ", r"(?:ソナ|ニソ)([エヱ])"),
    ]),
    ("E 名詞・助詞", [
        ("故", r"ユ([エヱ])"),
        ("前", r"(?<!タ)マ([エヱ])(?:ニ|ノ|ハ|$)"),
        ("末", r"ノス([エヱ])"),
        ("古", r"イニシ([エヱ])"),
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
            print(f"  {label:<14} エ{c['エ']:>4} ヱ{c['ヱ']:>4}   " + " / ".join(ex[k] for k in "ヱエ" if k in ex))
        t = gt["エ"] + gt["ヱ"]
        print(f"  {'計':<14} エ{gt['エ']:>4} ヱ{gt['ヱ']:>4}   ヱの割合 {gt['ヱ'] / t:.0%}" if t else "")


if __name__ == "__main__":
    main()
