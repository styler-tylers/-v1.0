"""第 17 回: シュレーバーの体系の章と体験の章、本文だけの一様さ。

事前の記録: notes/2026-12-04 知覚の違い 第17回の事前の記録（シュレーバーの体系の章と体験の章）.md
手順・語のベクトルは第 8 回と同じ（参照の本 16 冊だけ）。

使い方: python3 perception/schreber_chapters.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import coherence as C  # noqa: E402
from fetch_texts import REFERENCE  # noqa: E402
from memoir import subset  # noqa: E402

REFS = list(REFERENCE)
# schreber.txt の章の番号（0 から）: 3 = 第 I 章 … 24 = 第 XXII 章（5 = 削除された第 III 章）
ROMAN = {3 + i: r for i, r in enumerate(
    "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII".split())}
NARRATIVE = {"IV", "VI", "VII", "VIII", "IX", "X"}
SYSTEM = {"I", "II", "XI", "XIII", "XV", "XVI", "XVII", "XVIII", "XIX", "XXI"}
MAIN = set(range(1, 25))  # 序文・はじめに・第 I〜XXII 章
COMPARE = ["bismarck", "may", "freud", "haeckel", "lorber", "kerner", "steiner"]


def chaps(names):
    return {i for i, r in ROMAN.items() if r in names}


def main():
    C.NAMES = ["schreber", "strindberg_inferno"] + COMPARE + REFS
    books = C.load()
    idx, vec, _, _ = C.build_vectors(books, REFS)
    sch = books["schreber"]
    parts = {
        "体系の章": subset(sch, chaps(SYSTEM)),
        "体験の章": subset(sch, chaps(NARRATIVE)),
        "本文だけ": subset(sch, MAIN),
        "付録（追記・Anhang・裁判の文書など）": subset(sch, set(range(25, 31))),
        "全体（第 6〜14 回）": sch,
    }
    st = {}
    for n, b in parts.items():
        S, _ = C.sentence_vectors(b, idx, vec)
        st[n] = C.chunk_stats(S)
        print(f"  {n}: 語 {sum(len(t) for t in b['toks'])}, かたまり {len(st[n])}")
    for n in ["strindberg_inferno"] + COMPARE:
        S, _ = C.sentence_vectors(books[n], idx, vec)
        st[n] = C.chunk_stats(S)

    for lab, j in [("一様さ（主）", 4), ("隣の文との類似度", 3)]:
        print(f"\n{lab}")
        for n in sorted(st, key=lambda n: -st[n][:, j].mean()):
            print(f"  {n:22s} {st[n][:, j].mean():.4f} ± {st[n][:, j].std():.4f}（{len(st[n])}）")
        d, p = C.perm_test(st["体系の章"][:, j], st["体験の章"][:, j])
        print(f"  予想 1: 体系 − 体験 {d:+.4f}, p = {p:.4f}")
        if j == 4:
            print(f"  予想 2: 体験の章 {st['体験の章'][:, j].mean():.4f} > Inferno {st['strindberg_inferno'][:, j].mean():.4f}: "
                  f"{st['体験の章'][:, j].mean() > st['strindberg_inferno'][:, j].mean()}")
            top = max(COMPARE, key=lambda n: st[n][:, j].mean())
            d, p = C.perm_test(st["本文だけ"][:, j], st["lorber"][:, j])
            print(f"  予想 3: 本文だけ {st['本文だけ'][:, j].mean():.4f}、対照の最高 {top} {st[top][:, j].mean():.4f}。"
                  f"本文だけ − lorber {d:+.4f}, p = {p:.4f}")


if __name__ == "__main__":
    main()
