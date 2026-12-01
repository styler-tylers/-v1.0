#!/usr/bin/env python3
"""nēvo による解析 第 90 巡: N256（同じ植物とされた本草の頁と、薬学の頁の断片のラベル）。第 297 節の事前の登録どおり。

    python3 voynich/nevo_round90.py
"""
import random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus, ivtff  # noqa: E402
from pharma_near_pairs import ed  # noqa: E402

HERE = Path(__file__).resolve().parent
PAIRS = [("f2r", "f102r1", 3, 2), ("f19r", "f102r2", 3, 1), ("f19v", "f102v1", 2, 2), ("f23v", "f102r2", 3, 1), ("f33r", "f102r2", 1, 2),
         ("f38r", "f102r1", 3, 1), ("f48r", "f102r2", 1, 1), ("f48v", "f89v2", 3, 4), ("f90v1", "f100r", 1, 3), ("f93r", "f100r", 1, 3)]


def fragments():
    """{頁: {段: [Lf のラベルの語（ZL の順）]}}。段は ZL の容器のラベル（Lc）で区切る。容器の無い頁は ZL の注記の段を使えないので、表の段を使う"""
    import csv
    rows = list(csv.DictReader(open(HERE / "notes" / "薬学ラベル対応表.csv", encoding="utf-8-sig")))
    out = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["種類"] != "薬壺":
            out[r["頁"]][int(r["段"])].append((int(r["段内の順"]), r["ラベル"], r["ロカス"]))
    return {p: {d: [x for x in sorted(v)] for d, v in ds.items()} for p, ds in out.items()}


def main():
    args = corpus.make_parser("").parse_args([]); args.locus = "P"
    _, lines = corpus.load_lines(args)
    opts = corpus.word_options(args)
    W, meta = defaultdict(list), {}
    for ln in lines:
        W[ln.page.name] += ivtff.words(ln.raw, opts)
        meta[ln.page.name] = (ln.page.get("L"), ln.page.get("I"))
    herbal = {L: sorted(p for p, (l, i) in meta.items() if i == "H" and l == L) for L in ("A", "B")}
    F = fragments()
    pct, used = [], []
    rng = random.Random(2044)
    for H, P, r, c in PAIRS:
        frs = F.get(P, {}).get(r, [])
        if len(frs) < c:
            print(f"  {H}–{P}[{r},{c}]: 断片が見つからない（段 {r} の植物のラベル {len(frs)}）"); continue
        _, w, loc = frs[c - 1]
        w = w.split()[0]
        L = meta[H][0]; pool = herbal[L]
        d = {p: min(ed(w, x) for x in set(W[p])) for p in pool}
        vals = sorted(d.values()); dv = d[H]
        below = sum(v < dv for v in vals); eq = sum(v == dv for v in vals)
        q = (below + (eq - 1) / 2) / (len(vals) - 1)
        pct.append(q); used.append((H, P, r, c, w, loc, dv, L, len(pool)))
        print(f"  {H}（言語 {L}）– {loc} `{w}`: 距離 {dv}（本草 {len(pool)} 頁の最小 {vals[0]}・中央値 {np.median(vals):.0f}）  百分位 {q:.3f}")
    obs = np.mean(pct)
    null = []
    pools = [herbal[u[7]] for u in used]
    dists = []
    for H, P, r, c, w, loc, dv, L, n in used:
        pool = herbal[L]; d = {p: min(ed(w, x) for x in set(W[p])) for p in pool}
        vals = sorted(d.values()); dists.append((d, vals))
    for _ in range(10000):
        s = []
        for (d, vals), pool in zip(dists, pools):
            pk = pool[rng.randrange(len(pool))]; dv = d[pk]
            below = sum(v < dv for v in vals); eq = sum(v == dv for v in vals)
            s.append((below + (eq - 1) / 2) / (len(vals) - 1))
        null.append(np.mean(s))
    p = (sum(x <= obs + 1e-12 for x in null) + 1) / (len(null) + 1)
    print(f"=== N256 組 {len(pct)}  百分位の平均 {obs:.3f}（無作為の平均 {np.mean(null):.3f}）  片側 p {p:.4f}")
    # 記述: f39v と f95r2
    hp = herbal["A"] + herbal["B"]
    top = [x for x, _ in Counter(x for q in hp for x in W[q]).most_common(100)]
    V = {q: np.array([Counter(W[q])[x] for x in top], float) for q in hp}
    cs = lambda a, b: V[a] @ V[b] / (np.linalg.norm(V[a]) * np.linalg.norm(V[b]) + 1e-12)  # noqa: E731
    allc = sorted(cs(a, b) for i, a in enumerate(hp) for b in hp[i + 1:])
    v = cs("f39v", "f95r2")
    print(f"（記述）f39v（{meta['f39v'][0]}）と f95r2（{meta['f95r2'][0]}）の余弦 {v:.3f}: 本草の頁の組 {len(allc)} 組の中で上から {1 - np.searchsorted(allc, v) / len(allc):.1%}")


if __name__ == "__main__":
    main()
