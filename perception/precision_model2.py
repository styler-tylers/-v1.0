"""第 7 回: 予測と感覚の確かさを分けたモデル。

幻聴の傾向が高い人での 3 つの報告
  R1 検出の閾値が高い / R2 条件づけ幻聴が多い / R3 あいまいな図形で感覚の手がかりを重く見る
を、確かさ（精度）πs・πa・πh で同時に再現できるかを調べる。
事前の記録: notes/2026-12-03 知覚の違い 第7回の事前の記録（予測と感覚の確かさを分けたモデル）.md

使い方: python3 perception/precision_model2.py
      python3 perception/precision_model2.py --low-threshold   # 第 13 回: R1 を逆向き（閾値が低い）にする
"""
import itertools
import math
import sys

import numpy as np

LOG2 = np.round(np.arange(-2.0, 2.001, 0.25), 2)  # 対数 2 の目盛り
P_PRIOR = 0.75
D_AT_THRESHOLD = 1.35  # 75% 検出に相当する d'（無偏の基準で Φ(d'/2)≈0.75）


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def r1_threshold(ps):
    return 1 / math.sqrt(ps)


def r2_ch_rate(ps, pa):
    gamma = 2 * pa / (pa + ps)
    L = math.log(P_PRIOR / (1 - P_PRIOR))
    d = D_AT_THRESHOLD
    # 音なし: x ~ N(0,1)、対数尤度比 = d*x - d^2/2。事後 > 0 ⇔ x > (d^2/2 - gamma*L)/d
    cut = (d * d / 2 - gamma * L) / d
    return 1 - phi(cut)


def r3_cue_weight(ps, ph):
    return ps / (ps + ph)


BASE = (r1_threshold(1), r2_ch_rate(1, 1), r3_cue_weight(1, 1))


def direction(ps, pa, ph):
    vals = (r1_threshold(ps), r2_ch_rate(ps, pa), r3_cue_weight(ps, ph))
    return tuple(int(np.sign(round(v - b, 12))) for v, b in zip(vals, BASE)), vals


TARGET = (-1, 1, 1) if "--low-threshold" in sys.argv else (1, 1, 1)


def main():
    print(f"目標の向き（R1, R2, R3）: {TARGET}")
    print(f"基準: 閾値 {BASE[0]:.3f}, 条件づけ幻聴の率 {BASE[1]:.3f}, 手がかりの重み {BASE[2]:.3f}\n")
    # MA: πa = πh = πp
    hits_a, best_a = [], 0
    for ls, lp in itertools.product(LOG2, LOG2):
        d, _ = direction(2 ** ls, 2 ** lp, 2 ** lp)
        k = sum(x == t for x, t in zip(d, TARGET))
        best_a = max(best_a, k)
        if d == TARGET:
            hits_a.append((ls, lp))
    print(f"MA（予測の確かさは一つ）: 再現する点 {len(hits_a)} / {len(LOG2) ** 2}, 最大の一致数 {best_a}/3")

    hits_b, best_b = [], 0
    for ls, la, lh in itertools.product(LOG2, LOG2, LOG2):
        d, _ = direction(2 ** ls, 2 ** la, 2 ** lh)
        k = sum(x == t for x, t in zip(d, TARGET))
        best_b = max(best_b, k)
        if d == TARGET:
            hits_b.append((ls, la, lh))
    print(f"MB（πs・πa・πh）: 再現する点 {len(hits_b)} / {len(LOG2) ** 3}, 最大の一致数 {best_b}/3")
    if hits_b:
        h = np.array(hits_b)
        print(f"  log2 πs の範囲 {h[:, 0].min():+.2f}〜{h[:, 0].max():+.2f}")
        print(f"  log2 πa の範囲 {h[:, 1].min():+.2f}〜{h[:, 1].max():+.2f}")
        print(f"  log2 πh の範囲 {h[:, 2].min():+.2f}〜{h[:, 2].max():+.2f}")
        print(f"  すべての点で πs < 1: {bool(np.all(h[:, 0] < 0))}")
        print(f"  すべての点で πs > 1: {bool(np.all(h[:, 0] > 0))}")
        print(f"  すべての点で πa > πs: {bool(np.all(h[:, 1] > h[:, 0]))}（割合 {np.mean(h[:, 1] > h[:, 0]):.2f}）")
        print(f"  すべての点で πh < πs: {bool(np.all(h[:, 2] < h[:, 0]))}")
        print(f"  すべての点で log2 πh < log2 πs（πh は πs より大きく下がる）: {bool(np.all(h[:, 2] < h[:, 0]))}")
        print(f"  πa が下がる（log2 πa < 0）点の割合: {np.mean(h[:, 1] < 0):.2f}")
        print(f"  πa が基準のまま（log2 πa = 0）の点がある: {bool(np.any(h[:, 1] == 0))}")
        # πh が基準のままで再現できる点はあるか（予言 3 が必然かどうか）
        print(f"  πh が基準以上（log2 πh ≥ 0）で再現する点: {int(np.sum(h[:, 2] >= 0))}")
    print("\n例: πs を半分（log2 = −1）にしたとき")
    for la, lh in [(0, 0), (0, -1), (0, -1.5), (1, -1.5)]:
        d, v = direction(0.5, 2 ** la, 2 ** lh)
        print(f"  log2 πa {la:+.1f}, log2 πh {lh:+.1f}: 閾値 {v[0]:.3f}, 幻聴の率 {v[1]:.3f}, 手がかりの重み {v[2]:.3f}, 向き {d}")


if __name__ == "__main__":
    main()
