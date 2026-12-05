"""第 16 回: 判断の基準 b を加えたモデル。Powers ら 2017 と Benrimoh ら 2024 を同じモデルで再現できるか。

事前の記録: notes/2026-12-04 知覚の違い 第16回の事前の記録（判断の基準を加えたモデル）.md

使い方: python3 perception/precision_model3.py
"""
import itertools
import math

import numpy as np

LOG2 = np.round(np.arange(-2.0, 2.001, 0.5), 2)
BIAS = np.round(np.arange(-1.0, 1.001, 0.25), 2)
K0 = 1.0
Z75 = 0.674
L = math.log(0.75 / 0.25)


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def observe(ps, pa, b):
    k = K0 - b
    thr = (k + Z75) / math.sqrt(ps)
    d = k + Z75                          # 各人の閾値での感度
    gamma = 2 * pa / (pa + ps)
    ch = 1 - phi(k - gamma * L / d)      # 条件づけ幻聴（音なし・手がかりあり）
    fa = 1 - phi(k)                      # 手がかりの無い誤答
    return thr, ch, fa, ch - fa


BASE = observe(1, 1, 0)


def sign(v, b0):
    return int(np.sign(round(v - b0, 12)))


def search(target_thr):
    hits = []
    for ls, la, b in itertools.product(LOG2, LOG2, BIAS):
        if ls >= 0:                       # 感度は下がる（πs < 1）
            continue
        thr, ch, fa, up = observe(2 ** ls, 2 ** la, b)
        if sign(thr, BASE[0]) == target_thr and sign(ch, BASE[1]) == 1:
            hits.append((ls, la, b, up - BASE[3]))
    return np.array(hits)


def main():
    print(f"基準: 閾値 {BASE[0]:.3f}, 条件づけ幻聴 {BASE[1]:.3f}, 手がかり無しの誤答 {BASE[2]:.3f}, 上乗せ {BASE[3]:.3f}")
    total = sum(1 for ls in LOG2 if ls < 0) * len(LOG2) * len(BIAS)
    for name, tt in [("P（Powers: 閾値↓・感度↓・条件づけ幻聴↑）", -1), ("B（Benrimoh: 閾値↑・感度↓・条件づけ幻聴↑）", 1)]:
        h = search(tt)
        print(f"\n{name}: 再現する点 {len(h)} / {total}")
        if not len(h):
            continue
        print(f"  b = 0 で再現する点: {int(np.sum(h[:, 2] == 0))}")
        print(f"  b の範囲 {h[:, 2].min():+.2f}〜{h[:, 2].max():+.2f}、すべて b > 0: {bool(np.all(h[:, 2] > 0))}")
        b0 = h[h[:, 2] == 0]
        if len(b0):
            print(f"  b = 0 の点はすべて πa > πs: {bool(np.all(b0[:, 1] > b0[:, 0]))}")
        eq = h[h[:, 1] == h[:, 0]]
        print(f"  πa = πs（連合の予測が強まらない）で再現する点: {len(eq)}")
        up = h[h[:, 3] > 1e-12]
        print(f"  手がかりの上乗せが基準より増える点: {len(up)}、そのうち πa > πs: {int(np.sum(up[:, 1] > up[:, 0]))}")
        nonup = h[h[:, 3] <= 1e-12]
        print(f"  上乗せが増えない点: {len(nonup)}（πa ≤ πs の点 {int(np.sum(nonup[:, 1] <= nonup[:, 0]))}）")

    print("\n確かめ: 上乗せが増える点の全体（πs < 1、目標を問わない）")
    allup = [(ls, la, b) for ls, la, b in itertools.product(LOG2, LOG2, BIAS)
             if ls < 0 and observe(2 ** ls, 2 ** la, b)[3] - BASE[3] > 1e-12]
    a = np.array(allup)
    print(f"  {len(a)} 点、そのうち πa > πs: {int(np.sum(a[:, 1] > a[:, 0]))}、πa ≤ πs: {int(np.sum(a[:, 1] <= a[:, 0]))}")
    print("\n例（πs = 0.5）:")
    for la, b in [(-1, 0), (-1, 0.5), (0, 0), (0, 0.5), (1, 0), (1, 0.5)]:
        thr, ch, fa, up = observe(0.5, 2 ** la, b)
        print(f"  log2 πa {la:+d}, b {b:+.2f}: 閾値 {thr:.3f}, 条件づけ幻聴 {ch:.3f}, 誤答 {fa:.3f}, 上乗せ {up:.3f}")


if __name__ == "__main__":
    main()
