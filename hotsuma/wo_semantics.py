#!/usr/bin/env python3
"""ヲ で始まる語を全部挙げ、意味の分類ごとに ヲ と オ の割合を数える（第 4 回）。

語の境目は分からないが、5 音・7 音の句の頭は必ず語の頭になる。そこで「句の頭の ヲ/オ」だけを数える
（句の途中は助詞の を、語の中の音などが混じるので使わない）。

分類（意味は筆者の判断。語の読みは朝倉未魁サイトの訳と注に従った）:
  尊   目上・尊敬（御、親、翁、伯父、大君、おはします）
  治   統治・教え（治む、教ふ、長、ヲシテ、勅使）
  男   男・夫（男子、夫、一音の「ヲ（男）」＋は）
  他   上のどれでもない

使い方:
    python3 hotsuma/wo_semantics.py            # 語ごとの表と、分類ごとの合計
    python3 hotsuma/wo_semantics.py --rest     # どの語にも当たらなかった ヲ 頭の句も出す
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / "data" / "mikai_kana.json"

# (見出し, 分類, 歴史的仮名遣, 正規表現（句の頭から。先頭の [ヲオ] で判定）)
STEMS = [
    ("御（おほん・おん）", "尊", "お", r"^([ヲオ])[ヲオ]?ン(?!ナ)"),
    ("親・祖（おや）", "尊", "お", r"^([ヲオ])ヤ(?!ケ)"),
    ("翁（おきな）", "尊", "お", r"^([ヲオ])キナ"),
    ("伯父・祖父（をぢ・おほぢ）", "尊", "を/お", r"^([ヲオ])ヂ"),
    ("大君（おほきみ）", "尊", "お", r"^([ヲオ])[ヲオホ]キミ"),
    ("おはします", "尊", "お", r"^([ヲオ])ワ[シス]"),
    ("治む（をさむ）", "治", "を", r"^([ヲオ])サ[ムメマ]"),
    ("教ふ（をしふ）", "治", "を", r"^([ヲオ])シ[ヱエユ]"),
    ("長（をさ）", "治", "を", r"^([ヲオ])サ(?:ノ|ガ|ヒト|[ハバ]ヤ)"),
    ("ヲシテ", "治", "—", r"^([ヲオ])シテ"),
    ("勅使（をしか）", "治", "—", r"^([ヲオ])シカ"),
    ("男子（をのこ）", "男", "を", r"^([ヲオ])ノコ(?!ロ)"),
    ("夫（をせ）", "男", "を", r"^([ヲオ])セ"),
    ("男（を）＋は（ヲハ キミ・ヲハ アメトナリ）", "男", "を", r"^([ヲオ])ハ(?![リヨ])"),
    ("乙女（をとめ）", "他", "を", r"^([ヲオ])トメ"),
    ("己（おの）", "他", "お", r"^([ヲオ])ノ(?:ガ|レ|[ヅツ][カト]|オノ)"),
    ("思ふ（おもふ）", "他", "お", r"^([ヲオ])モ[イヒフエハワ]"),
    ("恐る（おそる）", "他", "お", r"^([ヲオ])ソ[レルロワ]"),
    ("驚く・衰ふ", "他", "お", r"^([ヲオ])[トド]ロ"),
    ("鬼（おに）", "他", "お", r"^([ヲオ])ニ"),
    ("行ふ（おこなふ）", "他", "お", r"^([ヲオ])コナ"),
    ("送る・後る", "他", "お/おく", r"^([ヲオ])ク[リルレ]"),
    ("織る・居る（をる）", "他", "を", r"^([ヲオ])[リル](?!ン)"),
    ("終る（をはる）", "他", "を", r"^([ヲオ])ワ[リルレ]"),
    ("大（おほ）", "他", "お", r"^([ヲオ])[ヲオホ](?![ン]|キミ)"),
]


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    return [(n, h) for a in sorted(d) for n in sorted(d[a])
            for h in re.sub(r"[\s　]+", " ", d[a][n][0]).split()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=str(DEFAULT))
    ap.add_argument("--rest", action="store_true")
    a = ap.parse_args()
    halves = load(a.file)
    heads = [(n, h) for n, h in halves if h[:1] in "ヲオ"]

    per = {s[0]: Counter() for s in STEMS}
    cls = Counter()
    rest = Counter()
    for n, h in heads:
        for head, c, _, pat in STEMS:
            m = re.match(pat, h)
            if m:
                per[head][m.group(1)] += 1
                cls[(c, m.group(1))] += 1
                break
        else:
            cls[("未分類", h[0])] += 1
            if h[0] == "ヲ":
                rest[h[:4]] += 1

    print(f"句の数 {len(halves)}  句の頭が ヲ {sum(1 for _, h in heads if h[0] == 'ヲ')}"
          f"  オ {sum(1 for _, h in heads if h[0] == 'オ')}\n")
    print(f"{'語':<18}{'分類':<4}{'歴史的':<6}{'ヲ':>5}{'オ':>5}  ヲ の割合")
    for head, c, hist, _ in STEMS:
        w, o = per[head]["ヲ"], per[head]["オ"]
        if w + o:
            print(f"{head:<18}{c:<4}{hist:<6}{w:>5}{o:>5}  {w / (w + o):>5.0%}")

    print("\n分類ごとの合計（句の頭）")
    tw = sum(v for (c, k), v in cls.items() if k == "ヲ")
    for c in ("尊", "治", "男", "他", "未分類"):
        w, o = cls[(c, "ヲ")], cls[(c, "オ")]
        print(f"  {c:<4} ヲ {w:>4}（ヲ 全体の {w / tw:>4.0%}）  オ {o:>4}   その分類での ヲ の割合 "
              + (f"{w / (w + o):.0%}" if w + o else "—"))
    if a.rest:
        print("\n未分類の ヲ 頭:", " ".join(f"{k}{v}" for k, v in rest.most_common()))


if __name__ == "__main__":
    main()
