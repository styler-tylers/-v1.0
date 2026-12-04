"""第 14 回: 危機の手記と同じ作家の対照（Strindberg、Nerval）。

事前の記録: notes/2026-12-04 知覚の違い 第14回の事前の記録（危機の手記と同じ作家の対照）.md
手順・語のベクトルは第 8 回（uniformity.py）と同じ（参照の本 16 冊だけ）。

使い方: python3 perception/memoir.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import coherence as C  # noqa: E402
from fetch_texts import REFERENCE  # noqa: E402

REFS = list(REFERENCE)
EARLIER = ["schreber", "bismarck", "may", "freud", "haeckel", "lorber", "kerner", "steiner"]
# nerval.txt の章の番号（0 から）。5・6 = Aurelia、2・3・7〜10 = ほかの作品（解説・序文・題の章は除く）
NERVAL_CRISIS = {5, 6}
NERVAL_CONTROL = {2, 3, 7, 8, 9, 10}


def subset(book, chaps):
    keep = [i for i, c in enumerate(book["chap"]) if c in chaps]
    return {k: [book[k][i] for i in keep] for k in ("sents", "toks", "chap")}


def stats(book, idx, vec):
    S, _ = C.sentence_vectors(book, idx, vec)
    return C.chunk_stats(S)


def main():
    C.NAMES = EARLIER + ["strindberg_inferno", "strindberg_beichte", "nerval"] + REFS
    books = C.load()
    idx, vec, _, _ = C.build_vectors(books, REFS)
    books["nerval_aurelia"] = subset(books["nerval"], NERVAL_CRISIS)
    books["nerval_other"] = subset(books["nerval"], NERVAL_CONTROL)
    names = EARLIER + ["strindberg_inferno", "strindberg_beichte", "nerval_aurelia", "nerval_other"]
    st = {n: stats(books[n], idx, vec) for n in names}

    for lab, j in [("一様さ（主）", 4), ("隣の文との類似度", 3)]:
        m = {n: st[n][:, j].mean() for n in names}
        print(f"\n{lab}（高い順）")
        for i, n in enumerate(sorted(m, key=lambda n: -m[n])):
            print(f"  {i + 1:2d}. {n:19s} {m[n]:.4f} ± {st[n][:, j].std():.4f}（かたまり {len(st[n])}）")
        for a, b in [("strindberg_inferno", "strindberg_beichte"), ("nerval_aurelia", "nerval_other")]:
            d, p = C.perm_test(st[a][:, j], st[b][:, j])
            print(f"    {a} − {b}: {d:+.4f}, p = {p:.4f} {'有意' if p < 0.05 / 2 else ''}")
        if j == 4:
            print("  予想 3: 危機の手記はシュレーバーより低いか: "
                  + ", ".join(f"{n} {'低い' if m[n] < m['schreber'] else '低くない'}"
                              for n in ("strindberg_inferno", "nerval_aurelia")))


if __name__ == "__main__":
    main()
