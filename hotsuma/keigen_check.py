#!/usr/bin/env python3
"""慧眼『伊呂波音訓伝』（明和9年/1772）が「を＝男・陽」とする語を、ホツマツタヱがどう書くか（第 6 回）。

慧眼の語（巻3 丁一ウ〜丁四オ）:
  男・自（おのづから）・女（をみな）・及ぶ、および「陽訓」の三十語のうち本文で読めた 畏・游・踊・劫・興・追。
  （「下ろす」の を も挙げるが、ホツマには例がない）
比較のため、慧眼が挙げていない 驚く も入れる。

使い方:
    python3 hotsuma/keigen_check.py
"""
import json
import re
from collections import Counter
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent / "data" / "mikai_kana.json"

WORDS = [
    ("男（をのこ・をとこ）", r"^([オヲ])(?:ノコ(?!ロ)|トコ)"),
    ("自（おのづから）", r"([オヲ])ノ[ヅツ][カト]"),
    ("女（をみな・をんな）", r"^([オヲ])(?:ミナ(?!ク|リ)|ンナ)"),
    ("及（およぶ）", r"([オヲ])ヨ[ブビバベボ]"),
    ("畏（おそる）", r"([オヲ])ソ[レルリラロ]"),
    ("游（およぐ）", r"([オヲ])ヨ[ガギグゲ]"),
    ("踊（をどる）", r"([オヲ])[ドト]ル"),
    ("劫（おびやかす）", r"([オヲ])ビヤ"),
    ("興（おこる・おこす）", r"^([オヲ])コ[ルリラレサシスセ]"),
    ("追（おふ）", r"^([オヲ])[ヒフ](?:[テシ]|ツ[メク]|ヤ|マ|タ)"),
    ("（参考）驚（おどろく）", r"([オヲ])[ドト]ロ[カキクケ]"),
]


def main():
    d = json.load(open(DEFAULT, encoding="utf-8"))
    rows = [(n, re.sub(r"[\s　]+", " ", d[a][n][0])) for a in sorted(d) for n in sorted(d[a])]
    tot = Counter()
    print(f"{'語':<18}{'オ':>4}{'ヲ':>4}  例")
    for head, pat in WORDS:
        c, ex = Counter(), {}
        for n, t in rows:
            for half in t.split(" "):
                for m in re.finditer(pat, half):
                    c[m.group(1)] += 1
                    ex.setdefault(m.group(1), []).append(f"{n} {t}")
        if not head.startswith("（参考）"):
            tot.update(c)
        print(f"{head:<18}{c['オ']:>4}{c['ヲ']:>4}  " + " / ".join(e for k in "ヲオ" for e in ex.get(k, [])[:1]))
    print(f"\n慧眼が「を」とする語の合計: オ {tot['オ']}  ヲ {tot['ヲ']}")


if __name__ == "__main__":
    main()
