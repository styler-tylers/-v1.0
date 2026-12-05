"""第 22 回: 体系を持つ書き手の対照。シュレーバーの本文は、哲学者・神学者の続いた散文の中で特別か。

事前の記録: notes/2026-12-05 知覚の違い 第22回の事前の記録（体系を持つ書き手の対照）.md
候補 8 冊のうち Projekt Gutenberg-DE にあった 4 冊（Fichte・Stirner・Schleiermacher・Hegel）を主の群とする。
手順・語のベクトルは第 8・14・20 回と同じ（参照の本 16 冊だけ）。

使い方: python3 perception/systematic.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import coherence as C  # noqa: E402
from fetch_texts import REFERENCE  # noqa: E402
from memoir import subset  # noqa: E402
from nietzsche import JENSEITS  # noqa: E402
from schreber_chapters import MAIN  # noqa: E402

REFS = list(REFERENCE)
# 章の番号（0 から）。題・編者の文・序文（Vorrede / Vorwort / Einleitung）・目次を除く
KEEP = {
    "sys_fichte": set(range(4, 11)),          # 第 1〜3 書（7〜10 は第 3 書の節）
    "sys_stirner": set(range(2, 16)),         # 0 = 目次、1 = 序（Ich hab' Mein' Sach' …）
    "sys_schleiermacher": set(range(1, 7)),   # 0 = 編者の序（削除の注）
    "sys_hegel": None,                        # main() で見出しから決める
}
SECONDARY = ["haeckel", "steiner"]


def hegel_keep(book):
    """序文（Vorrede）と編者の文を除く。Vorrede の次の章（Einleitung）から最後まで。"""
    first = {}
    for s, c in zip(book["sents"], book["chap"]):
        first.setdefault(c, s)
    chaps = sorted(first)
    start = next(c for c in chaps if first[c].strip().startswith("Einleitung"))
    return {c for c in chaps if c >= start}, start, len(chaps)


def main():
    C.NAMES = ["schreber", "nietzsche_jenseits"] + list(KEEP) + SECONDARY + REFS
    books = C.load()
    keep_h, start, n = hegel_keep(books["sys_hegel"])
    print(f"Hegel: 章 {start}〜{n - 1} を使う（Einleitung から）")
    KEEP["sys_hegel"] = keep_h
    idx, vec, _, _ = C.build_vectors(books, REFS)
    parts = {"シュレーバー本文": subset(books["schreber"], MAIN)}
    for k, ch in KEEP.items():
        parts[k] = subset(books[k], ch)
    parts["参考 善悪の彼岸"] = subset(books["nietzsche_jenseits"], JENSEITS)
    for k in SECONDARY:
        parts["参考 " + k] = books[k]
    st = {}
    for n_, b in parts.items():
        S, _ = C.sentence_vectors(b, idx, vec)
        st[n_] = C.chunk_stats(S)
        print(f"  {n_}: 語 {sum(len(t) for t in b['toks'])}, かたまり {len(st[n_])}")
    main_grp = [k for k in KEEP if len(st[k]) >= 10]
    print(f"主の群（かたまり 10 以上）: {main_grp}")
    for lab, j in [("一様さ（主）", 4), ("隣の文との類似度", 3)]:
        print(f"\n{lab}")
        for n_ in sorted(st, key=lambda n_: -st[n_][:, j].mean()):
            print(f"  {n_:22s} {st[n_][:, j].mean():.4f} ± {st[n_][:, j].std():.4f}（{len(st[n_])}）")
        s = st["シュレーバー本文"][:, j].mean()
        m = np.array([st[k][:, j].mean() for k in main_grp])
        if j == 4:
            print(f"  予想 1: 主の群で シュレーバー以上の本 {int(np.sum(m >= s))} / {len(m)}")
            z = (s - m.mean()) / m.std(ddof=1)
            print(f"  予想 2: 主の群の平均 {m.mean():.4f}, 標準偏差 {m.std(ddof=1):.4f}, シュレーバーの z = {z:.2f}")
            for k in main_grp:
                d, p = C.perm_test(st["シュレーバー本文"][:, j], st[k][:, j])
                print(f"    事後: シュレーバー − {k} {d:+.4f}, p = {p:.4f}")


if __name__ == "__main__":
    main()
