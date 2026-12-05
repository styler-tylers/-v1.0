"""第 8 回: シュレーバーの「一様さ」は妄想に特有か。宗教・神秘の文章を対照に加え、語のベクトルを参照の本だけで作る。

事前の記録: notes/2026-12-03 知覚の違い 第8回の事前の記録（一様さは妄想に特有か）.md
手順は coherence.py（第 6 回）と同じ。違いは、機能語・語彙・共起を参照の本（fetch_texts.REFERENCE）だけから作ること。

使い方: python3 perception/uniformity.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import coherence as C  # noqa: E402
from fetch_texts import REFERENCE  # noqa: E402

TARGET = "schreber"
SECULAR = ["bismarck", "may", "freud"]
RELIGIOUS = ["haeckel", "lorber", "kerner", "steiner"]
COMPARE = [TARGET] + SECULAR + RELIGIOUS
REFS = list(REFERENCE)


def main():
    C.NAMES = COMPARE + REFS
    books = C.load()
    idx, vec, nstop, V = C.build_vectors(books, REFS)
    print(f"参照の本 {len(REFS)} 冊で語のベクトル: 機能語 {nstop} 語, 語彙 {V} 語, {C.DIM} 次元")
    ref_words = sum(len(t) for n in REFS for t in books[n]["toks"])
    print(f"  参照の本の語数 {ref_words}")
    stats = {}
    for n in COMPARE:
        S, _ = C.sentence_vectors(books[n], idx, vec)
        stats[n] = C.chunk_stats(S)
        print(f"  {n:9s} 文 {len(books[n]['sents']):6d}, 有効な文 {len(S):6d}, かたまり {len(stats[n])}")

    cols = {"一様さ（でたらめな組の平均・主）": 4, "つながりの増分": 0, "隣の文との類似度": 3}
    means = {}
    for lab, j in cols.items():
        m = {n: stats[n][:, j].mean() for n in COMPARE}
        means[lab] = m
        order = sorted(COMPARE, key=lambda n: -m[n])
        print(f"\n{lab}（高い順）")
        for n in order:
            grp = "対象" if n == TARGET else ("宗教" if n in RELIGIOUS else "世俗")
            print(f"  {order.index(n) + 1}. {n:9s} {grp}  {m[n]:+.4f} ± {stats[n][:, j].std():.4f}")
        for c in SECULAR + RELIGIOUS:
            d, p = C.perm_test(stats[TARGET][:, j], stats[c][:, j])
            flag = "有意" if p < 0.05 / 7 else ""
            print(f"    schreber − {c:8s}: {d:+.4f}, p = {p:.4f} {flag}")

    u = "一様さ（でたらめな組の平均・主）"
    j = cols[u]
    print("\n予想 1: シュレーバーの一様さは宗教・神秘 4 冊の範囲に入るか")
    lo = min(means[u][n] for n in RELIGIOUS)
    hi = max(means[u][n] for n in RELIGIOUS)
    s = means[u][TARGET]
    print(f"  範囲 {lo:+.4f}〜{hi:+.4f}、シュレーバー {s:+.4f} → {'入る' if lo <= s <= hi else '入らない'}")

    print("\n予想 2: 宗教・神秘 4 冊のかたまりと世俗 3 冊のかたまりの一様さ")
    rel = np.concatenate([stats[n][:, j] for n in RELIGIOUS])
    sec = np.concatenate([stats[n][:, j] for n in SECULAR])
    d, p = C.perm_test(rel, sec)
    print(f"  宗教 {rel.mean():+.4f}（{len(rel)}）、世俗 {sec.mean():+.4f}（{len(sec)}）、差 {d:+.4f}, p = {p:.4f}")
    # 本ごとの平均で比べる（かたまりの数の多い本に引きずられない確認、事後）
    rm = np.mean([means[u][n] for n in RELIGIOUS])
    sm = np.mean([means[u][n] for n in SECULAR])
    print(f"  （事後: 本ごとの平均の平均）宗教 {rm:+.4f}、世俗 {sm:+.4f}")

    a = "隣の文との類似度"
    order = sorted(COMPARE, key=lambda n: means[a][n])
    print(f"\n予想 3: 隣の文との類似度でシュレーバーは最低か → 低い順 {order.index(TARGET) + 1}/8"
          f"（最低は {order[0]}）")


if __name__ == "__main__":
    main()
