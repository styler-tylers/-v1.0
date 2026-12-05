"""第 20 回: ニーチェの最後の年（『Ecce Homo』と『Jenseits von Gut und Böse』）。

事前の記録: notes/2026-12-05 知覚の違い 第20回の事前の記録（ニーチェの最後の年）.md
『道徳の系譜』は Projekt Gutenberg-DE に無いので、事前の記録どおり Jenseits を対照の主にする。
手順・語のベクトルは第 8・14 回と同じ（参照の本 16 冊だけ）。

使い方: python3 perception/nietzsche.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import coherence as C  # noqa: E402
from fetch_texts import REFERENCE  # noqa: E402
from memoir import subset  # noqa: E402
from schreber_chapters import MAIN  # noqa: E402

REFS = list(REFERENCE)
# 章の番号（0 から）。題・序文（Vorwort / Vorrede）・1 文だけの章・結びの詩（Nachgesang）を除く
ECCE = {2, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14}
JENSEITS = set(range(2, 11))


def main():
    C.NAMES = ["schreber", "strindberg_inferno", "nietzsche_ecce", "nietzsche_jenseits"] + REFS
    books = C.load()
    idx, vec, _, _ = C.build_vectors(books, REFS)
    parts = {
        "Ecce Homo": subset(books["nietzsche_ecce"], ECCE),
        "Jenseits": subset(books["nietzsche_jenseits"], JENSEITS),
        "シュレーバー本文": subset(books["schreber"], MAIN),
        "Inferno": books["strindberg_inferno"],
    }
    st = {}
    for n, b in parts.items():
        S, _ = C.sentence_vectors(b, idx, vec)
        st[n] = C.chunk_stats(S)
        print(f"  {n}: 語 {sum(len(t) for t in b['toks'])}, かたまり {len(st[n])}")
    for lab, j in [("一様さ（主）", 4), ("隣の文との類似度", 3)]:
        print(f"\n{lab}")
        for n in sorted(st, key=lambda n: -st[n][:, j].mean()):
            print(f"  {n:12s} {st[n][:, j].mean():.4f} ± {st[n][:, j].std():.4f}（{len(st[n])}）")
        d, p = C.perm_test(st["Ecce Homo"][:, j], st["Jenseits"][:, j])
        print(f"  予想 1: Ecce Homo − Jenseits {d:+.4f}, p = {p:.4f}")
        if j == 4:
            s = st["シュレーバー本文"][:, j].mean()
            print("  予想 2: " + ", ".join(f"{n} {'低い' if st[n][:, j].mean() < s else '低くない'}"
                                        for n in ("Ecce Homo", "Jenseits")))


if __name__ == "__main__":
    main()
