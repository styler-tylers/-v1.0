"""第 11 回: 声の体験の文章と主題の語。一様さは主題の語だけで説明できるか。

事前の記録: notes/2026-12-03 知覚の違い 第11回の事前の記録（声の体験の文章と主題の語）.md
語のベクトルは第 8 回と同じく参照の本 16 冊だけで作る。

使い方: python3 perception/uniformity2.py              # 事前の記録どおり
      python3 perception/uniformity2.py --weighted   # 事後: 回数で重みづけした主題の語を除く
"""
import math
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import coherence as C  # noqa: E402
from fetch_texts import REFERENCE  # noqa: E402

TARGET = "schreber"
SECULAR = ["bismarck", "may", "freud"]
VOICE = ["lorber", "hildegard"]          # シュレーバーのほかの、声の体験から書かれた文章
OTHER_REL = ["haeckel", "kerner", "steiner"]
RELIGIOUS = OTHER_REL + VOICE           # 宗教・神秘 5 冊
COMPARE = [TARGET] + SECULAR + RELIGIOUS
REPLICA = "lorber2"
REFS = list(REFERENCE)
N_TOPIC = 100


def topic_words(book, ref_freq, ref_total, n):
    f = Counter(w for t in book["toks"] for w in t)
    tot = sum(f.values())
    score = {w: math.log((c + 1) / tot) - math.log((ref_freq.get(w, 0) + 1) / ref_total)
             for w, c in f.items() if c >= 10}
    return [w for w, _ in sorted(score.items(), key=lambda kv: -kv[1])[:n]]


def uniformity(book, idx, vec, drop=()):
    if drop:
        idx = {w: i for w, i in idx.items() if w not in set(drop)}
    S, _ = C.sentence_vectors(book, idx, vec)
    return C.chunk_stats(S)[:, 4]


def report(title, u, extra=()):
    m = {n: u[n].mean() for n in u}
    order = sorted(m, key=lambda n: -m[n])
    print(f"\n{title}（高い順）")
    for i, n in enumerate(order):
        grp = ("対象" if n == TARGET else "声" if n in VOICE else "宗教" if n in OTHER_REL
               else "世俗" if n in SECULAR else "再現")
        print(f"  {i + 1:2d}. {n:9s} {grp}  {m[n]:.4f} ± {u[n].std():.4f}（{len(u[n])}）")
    return m


def main():
    C.NAMES = COMPARE + [REPLICA] + REFS
    books = C.load()
    idx, vec, nstop, V = C.build_vectors(books, REFS)
    ref_freq = Counter(w for n in REFS for t in books[n]["toks"] for w in t)
    ref_total = sum(ref_freq.values())
    names = COMPARE + [REPLICA]

    base = {n: uniformity(books[n], idx, vec) for n in names}
    mb = report("副解析: 主題の語を除かない一様さ", base)

    topics = {n: topic_words(books[n], ref_freq, ref_total, N_TOPIC) for n in names}
    for n in names:
        print(f"  {n} の主題の語（上位 15）: {' '.join(topics[n][:15])}")
    drop = {n: uniformity(books[n], idx, vec, topics[n]) for n in names}
    md = report(f"主解析: 主題の語（上位 {N_TOPIC}）を除いた一様さ", drop)

    print("\n予想 1: 主題の語を除いたシュレーバーは、宗教・神秘 5 冊の範囲に入るか")
    lo, hi = min(md[n] for n in RELIGIOUS), max(md[n] for n in RELIGIOUS)
    print(f"  範囲 {lo:.4f}〜{hi:.4f}、シュレーバー {md[TARGET]:.4f} → {'入る' if lo <= md[TARGET] <= hi else '入らない'}")
    for c in SECULAR + RELIGIOUS:
        d, p = C.perm_test(drop[TARGET], drop[c])
        print(f"    schreber − {c:9s}: {d:+.4f}, p = {p:.4f} {'有意' if p < 0.05 / 8 else ''}")

    print("\n予想 2: 宗教・神秘 − 世俗 の差は、除く前の半分より小さくなるか")
    def gap(u):
        return np.concatenate([u[n] for n in RELIGIOUS]).mean() - np.concatenate([u[n] for n in SECULAR]).mean()
    g0, g1 = gap(base), gap(drop)
    d, p = C.perm_test(np.concatenate([drop[n] for n in RELIGIOUS]), np.concatenate([drop[n] for n in SECULAR]))
    print(f"  除く前 {g0:+.4f}、除いた後 {g1:+.4f}（比 {g1 / g0:.2f}）。除いた後の差の検定 p = {p:.4f}")

    print("\n予想 3: hildegard（副解析）は haeckel・kerner・steiner のどれよりも高いか")
    print(f"  hildegard {mb['hildegard']:.4f}、ほか " + ", ".join(f"{n} {mb[n]:.4f}" for n in OTHER_REL)
          + f" → {'高い' if all(mb['hildegard'] > mb[n] for n in OTHER_REL) else '高くない'}")

    print("\n予想 4: lorber2 と lorber の差")
    print(f"  副解析 {abs(mb[REPLICA] - mb['lorber']):.4f}、主解析 {abs(md[REPLICA] - md['lorber']):.4f}")

    print("\n事後: 主題の語の数を変えたとき（シュレーバー、宗教・神秘 5 冊の範囲、宗教 − 世俗）")
    for k in (50, 200):
        u = {n: uniformity(books[n], idx, vec, topic_words(books[n], ref_freq, ref_total, k)) for n in COMPARE}
        m = {n: u[n].mean() for n in u}
        print(f"  {k} 語: schreber {m[TARGET]:.4f}、範囲 {min(m[n] for n in RELIGIOUS):.4f}〜"
              f"{max(m[n] for n in RELIGIOUS):.4f}、差 {gap(u):+.4f}、順位 "
              + " > ".join(sorted(m, key=lambda n: -m[n])))




def posthoc_weighted():
    """事後: 主題の語を「回数 × 対数の比」の上位で選ぶ（よく使われる主題の語を除く）。"""
    C.NAMES = COMPARE + REFS
    books = C.load()
    idx, vec, _, _ = C.build_vectors(books, REFS)
    ref_freq = Counter(w for n in REFS for t in books[n]["toks"] for w in t)
    ref_total = sum(ref_freq.values())
    for k in (100, 300):
        u, tops = {}, {}
        for n in COMPARE:
            f = Counter(w for t in books[n]["toks"] for w in t)
            tot = sum(f.values())
            sc = {w: c * (math.log((c + 1) / tot) - math.log((ref_freq.get(w, 0) + 1) / ref_total))
                  for w, c in f.items() if c >= 10}
            tops[n] = [w for w, _ in sorted(sc.items(), key=lambda kv: -kv[1])[:k]]
            u[n] = uniformity(books[n], idx, vec, tops[n])
        m = report(f"事後: 回数で重みづけした主題の語（上位 {k}）を除いた一様さ", u)
        if k == 100:
            for n in (TARGET, "lorber", "hildegard"):
                print(f"  {n}: {' '.join(tops[n][:20])}")
        rel = np.concatenate([u[n] for n in RELIGIOUS]).mean()
        sec = np.concatenate([u[n] for n in SECULAR]).mean()
        print(f"  宗教 − 世俗 {rel - sec:+.4f}")
        d, p = C.perm_test(u[TARGET], u["lorber"])
        print(f"  schreber − lorber {d:+.4f}, p = {p:.4f}")


if __name__ == "__main__":
    posthoc_weighted() if "--weighted" in sys.argv else main()
