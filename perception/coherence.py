"""第 6 回: シュレーバーの文章のつながり（Bedi ら 2015 の first-order coherence）。

事前の記録: notes/2026-12-03 知覚の違い 第6回の事前の記録（シュレーバーの文章のつながり）.md
本文は fetch_texts.py で perception/data/ に取得しておく。

使い方:
  python3 perception/coherence.py            # 事前の記録どおりの主解析
  python3 perception/coherence.py --trim     # 追加: 各本の最初と最後の 5% を除く（前書き・付録の影響の確認）
  python3 perception/coherence.py --chapters # 追加: シュレーバーの章ごとの値
  python3 perception/coherence.py --no-target-training  # 事後: 語のベクトルを対照 4 冊だけで作る
  python3 perception/coherence.py --lexical  # 事後: ベクトルを使わず、内容語の重なり（Jaccard）で同じ比較
"""
import os
import re
import sys
from collections import Counter

import numpy as np

DATA = os.path.join(os.path.dirname(__file__), "data")
NAMES = ["schreber", "bismarck", "may", "haeckel", "freud"]
CONTROLS = NAMES[1:]
RNG = np.random.default_rng(20261203)

N_STOP = 150
MIN_FREQ = 5
MAX_VOCAB = 8000
WINDOW = 5
DIM = 100
MIN_WORDS = 3
CHUNK = 50
N_RANDOM_PAIRS = 1000
N_PERM = 10000

ABBR = ["z. B.", "d. h.", "u. s. w.", "usw.", "bzw.", "Dr.", "S.", "vgl.", "ca.", "etc.", "Nr.", "St."]
WORD = re.compile(r"[a-zäöüß]+")


def split_sentences(text):
    t = re.sub(r"\s+", " ", text)
    for i, a in enumerate(ABBR):
        t = t.replace(a, f"{i}")
    parts = re.split(r"(?<=[.!?:;])\s+(?=[A-ZÄÖÜ])", t)
    out = []
    for p in parts:
        for i, a in enumerate(ABBR):
            p = p.replace(f"{i}", a)
        out.append(p)
    return out


def load(trim=False):
    books = {}
    for n in NAMES:
        text = open(os.path.join(DATA, f"{n}.txt"), encoding="utf-8").read()
        chapters = text.split("\n\n\n")
        sents, chap = [], []
        for ci, ch in enumerate(chapters):
            for s in split_sentences(ch):
                sents.append(s)
                chap.append(ci)
        if trim:
            k = len(sents) // 20
            sents, chap = sents[k:len(sents) - k], chap[k:len(chap) - k]
        toks = [WORD.findall(s.lower()) for s in sents]
        books[n] = {"sents": sents, "toks": toks, "chap": chap}
    return books


def build_vectors(books, train_names=None):
    train = {n: books[n] for n in (train_names or books)}
    freq = Counter(w for b in train.values() for t in b["toks"] for w in t)
    stop = {w for w, _ in freq.most_common(N_STOP)}
    vocab = [w for w, c in freq.most_common() if w not in stop and c >= MIN_FREQ][:MAX_VOCAB]
    idx = {w: i for i, w in enumerate(vocab)}
    V = len(vocab)
    co = np.zeros((V, V), dtype=np.float32)
    for b in train.values():
        # 共起は本の中の連続した語の流れ（文をまたぐ）で数える。機能語は流れから外す
        stream = [idx[w] for t in b["toks"] for w in t if w in idx]
        arr = np.array(stream)
        for d in range(1, WINDOW + 1):
            a, c = arr[:-d], arr[d:]
            np.add.at(co, (a, c), 1.0)
            np.add.at(co, (c, a), 1.0)
    total = co.sum()
    row = co.sum(axis=1, keepdims=True)
    col = co.sum(axis=0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log(co * total / (row @ col))
    ppmi = np.where(np.isfinite(pmi) & (pmi > 0), pmi, 0.0)
    ppmi = ppmi.astype(np.float32)
    U, S = randomized_svd(ppmi, DIM)
    vec = U * S
    vec /= np.linalg.norm(vec, axis=1, keepdims=True) + 1e-12
    return idx, vec, len(stop), V


def randomized_svd(M, k, oversample=20, n_iter=6):
    """上位 k 個の特異値・左特異ベクトル（乱択法。べき乗の反復で精度を上げる）。"""
    rng = np.random.default_rng(0)
    Q = rng.standard_normal((M.shape[1], k + oversample)).astype(M.dtype)
    Q, _ = np.linalg.qr(M @ Q)
    for _ in range(n_iter):
        Q, _ = np.linalg.qr(M.T @ Q)
        Q, _ = np.linalg.qr(M @ Q)
    B = Q.T @ M
    Ub, S, _ = np.linalg.svd(B, full_matrices=False)
    return (Q @ Ub)[:, :k], S[:k]


def sentence_vectors(b, idx, vec):
    out, keep = [], []
    for i, t in enumerate(b["toks"]):
        ids = [idx[w] for w in t if w in idx]
        if len(ids) >= MIN_WORDS:
            v = vec[ids].mean(axis=0)
            out.append(v / (np.linalg.norm(v) + 1e-12))
            keep.append(i)
    return np.array(out), keep


def chunk_stats(S):
    rows = []
    for start in range(0, len(S) - CHUNK + 1, CHUNK):
        X = S[start:start + CHUNK]
        adj = np.sum(X[:-1] * X[1:], axis=1)
        a = RNG.integers(0, CHUNK, N_RANDOM_PAIRS)
        c = RNG.integers(0, CHUNK, N_RANDOM_PAIRS)
        ok = a != c
        rnd = np.sum(X[a[ok]] * X[c[ok]], axis=1)
        rows.append((adj.mean() - rnd.mean(), adj.min(), adj.std(), adj.mean(), rnd.mean(), start))
    return np.array(rows)


def perm_test(x, y, n=N_PERM):
    obs = x.mean() - y.mean()
    pool = np.concatenate([x, y])
    cnt = 0
    for _ in range(n):
        RNG.shuffle(pool)
        d = pool[:len(x)].mean() - pool[len(x):].mean()
        if abs(d) >= abs(obs) - 1e-15:
            cnt += 1
    return obs, (cnt + 1) / (n + 1)


def lexical(books):
    """内容語の集合の重なり（Jaccard）で、隣の文 − でたらめな組 を比べる（ベクトルを使わない確認）。"""
    freq = Counter(w for b in books.values() for t in b["toks"] for w in t)
    stop = {w for w, _ in freq.most_common(N_STOP)}
    res = {}
    for n in NAMES:
        sets = [set(w for w in t if w not in stop) for t in books[n]["toks"]]
        sets = [x for x in sets if len(x) >= MIN_WORDS]
        rows = []
        for start in range(0, len(sets) - CHUNK + 1, CHUNK):
            X = sets[start:start + CHUNK]
            jac = lambda a, b: len(a & b) / len(a | b)
            adj = np.mean([jac(X[i], X[i + 1]) for i in range(CHUNK - 1)])
            a = RNG.integers(0, CHUNK, N_RANDOM_PAIRS)
            c = RNG.integers(0, CHUNK, N_RANDOM_PAIRS)
            rnd = np.mean([jac(X[i], X[j]) for i, j in zip(a, c) if i != j])
            rows.append((adj - rnd, adj, rnd))
        res[n] = np.array(rows)
    print("(事後: 内容語の重なり Jaccard)")
    for j, lab in enumerate(["増分", "隣の文", "でたらめな組"]):
        print(f"  {lab}: " + ", ".join(f"{n} {res[n][:, j].mean():.4f}" for n in NAMES))
    for c in CONTROLS:
        d, p = perm_test(res["schreber"][:, 0], res[c][:, 0])
        print(f"    増分 schreber − {c}: {d:+.4f}, p = {p:.4f}")


def main():
    trim = "--trim" in sys.argv
    books = load(trim=trim)
    if "--lexical" in sys.argv:
        lexical(books)
        return
    no_target = "--no-target-training" in sys.argv
    idx, vec, nstop, V = build_vectors(books, CONTROLS if no_target else None)
    if no_target:
        print("(事後: 語のベクトルを対照 4 冊だけで作る)")
    print(f"{'(追加: 前後 5% を除く) ' if trim else ''}機能語 {nstop} 語, 語彙 {V} 語, {DIM} 次元")
    stats, keeps = {}, {}
    for n in NAMES:
        S, keep = sentence_vectors(books[n], idx, vec)
        stats[n] = chunk_stats(S)
        keeps[n] = keep
        print(f"  {n}: 文 {len(books[n]['sents'])}, 有効な文 {len(S)}, かたまり {len(stats[n])}")
    labels = ["つながりの増分（主）", "最小値", "標準偏差", "隣の文との平均（参考）", "でたらめな組の平均（事後・参考）"]
    for j, lab in enumerate(labels):
        print(f"\n{lab}: かたまりの平均 ± 標準偏差")
        means = {n: stats[n][:, j].mean() for n in NAMES}
        order = sorted(NAMES, key=lambda n: means[n])
        for n in NAMES:
            print(f"  {n:9s} {means[n]:+.4f} ± {stats[n][:, j].std():.4f}  （低い順 {order.index(n) + 1}/5）")
        if j < 3:
            for c in CONTROLS:
                d, p = perm_test(stats["schreber"][:, j], stats[c][:, j])
                flag = "有意" if p < 0.05 / len(CONTROLS) else ""
                print(f"    schreber − {c}: {d:+.4f}, p = {p:.4f} {flag}")
            lo = min(means[c] for c in CONTROLS)
            hi = max(means[c] for c in CONTROLS)
            inside = lo <= means["schreber"] <= hi
            print(f"    対照の範囲 {lo:+.4f}〜{hi:+.4f} に入るか: {'入る' if inside else '入らない'}")

    if "--chapters" in sys.argv:
        print("\nシュレーバーの章ごとのつながりの増分（かたまりの最初の文の章で分類）")
        chap = books["schreber"]["chap"]
        keep = keeps["schreber"]
        by = {}
        for row in stats["schreber"]:
            c = chap[keep[int(row[5])]]
            by.setdefault(c, []).append(row[0])
        for c in sorted(by):
            v = np.array(by[c])
            print(f"  章 {c:2d}: {v.mean():+.4f}（かたまり {len(v)}）")


if __name__ == "__main__":
    main()
