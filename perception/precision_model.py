"""第 4 回: 予測の重みモデル。

精神病で報告される 4 つの違い（T1 錯視・T2 自己の打ち消し・T3 条件づけ幻聴・T4 ビーズ課題）を、
予測の重み w のつまみ 1〜3 個で同時に再現できるかを調べる。
事前の記録: notes/2026-12-02 知覚の違い 第4回の事前の記録（予測の重みモデル）.md

使い方: python3 perception/precision_model.py
"""
import itertools
import math

import numpy as np

RNG = np.random.default_rng(20261202)
BASE = 0.5
GRID = np.round(np.arange(0.05, 0.951, 0.05), 2)

# 報告の向き: 基準 (w=0.5) と比べた符号。+1 = 大きい、-1 = 小さい
TARGET = {"T1": -1, "T2": -1, "T3": +1, "T4": -1}


def t1_illusion(wL):
    """文脈の錯視の大きさ = 予測の重み。"""
    return wL


def t2_attenuation(wL):
    """自分で触る刺激の打ち消しの大きさ = 予測の重み。"""
    return wL


DPRIME = 1.0  # 事前の記録の値。--dprime で感度を確かめる


def t3_hallucination(wP, p_prior=0.75, dprime=None, n=None, rng=RNG):
    """音の無い試行で「聞こえた」と答える率。
    n を与えないと厳密な値、与えると n 試行で測った値（測定誤差つき）。"""
    d = DPRIME if dprime is None else dprime
    gamma = 2 * wP
    # 事後の対数オッズ = gamma*L + d*x - d^2/2 > 0  <=>  x > (d^2/2 - gamma*L)/d
    cut = (d * d / 2 - gamma * math.log(p_prior / (1 - p_prior))) / d
    p = 0.5 * (1 - math.erf(cut / math.sqrt(2)))
    if n is None:
        return p
    return float(rng.binomial(n, p) / n)


def t4_draws(wB, ratio=0.85, thresh=0.9, n=None, max_draws=50, rng=RNG):
    """ビーズ課題で決めるまでの平均のビーズ数。
    n を与えないと厳密な期待値（正味の数の分布を順に追う）、与えると n 回の平均。"""
    beta = 2 * (1 - wB)
    step = math.log(ratio / (1 - ratio))
    bound = math.log(thresh / (1 - thresh))
    if beta == 0:
        return float(max_draws)
    if n is None:
        need = math.ceil(bound / (beta * step) - 1e-12)  # 正味で何個多ければ決めるか
        dist = {0: 1.0}
        expect = 0.0
        for t in range(1, max_draws + 1):
            new = {}
            for k, pr in dist.items():
                for dk, q in ((1, ratio), (-1, 1 - ratio)):
                    new[k + dk] = new.get(k + dk, 0.0) + pr * q
            dist = {}
            for k, pr in new.items():
                if abs(k) >= need:
                    expect += t * pr
                else:
                    dist[k] = pr
        expect += max_draws * sum(dist.values())
        return expect
    beads = np.where(rng.random((n, max_draws)) < ratio, step, -step) * beta
    cum = np.abs(np.cumsum(beads, axis=1))
    hit = cum >= bound - 1e-12
    first = np.where(hit.any(axis=1), hit.argmax(axis=1) + 1, max_draws)
    return float(first.mean())


def profile(wL, wP, wB):
    return {
        "T1": t1_illusion(wL),
        "T2": t2_attenuation(wL),
        "T3": t3_hallucination(wP),
        "T4": t4_draws(wB),
    }


REF = profile(BASE, BASE, BASE)


def signs(p):
    out = {}
    for k, v in p.items():
        d = v - REF[k]
        out[k] = 0 if abs(d) < 1e-9 else int(np.sign(d))
    return out


def matches(p):
    return signs(p) == TARGET


# 計算を速くするため、T3・T4 は格子の値ごとに前もって計算しておく
T3_TAB = {w: t3_hallucination(w) for w in GRID}
T4_TAB = {w: t4_draws(w) for w in GRID}


def fast_profile(wL, wP, wB):
    return {"T1": wL, "T2": wL, "T3": T3_TAB[wP], "T4": T4_TAB[wB]}


def search(model):
    hits = []
    if model == "M1":
        for w in GRID:
            if matches(fast_profile(w, w, w)):
                hits.append((w,))
    elif model == "M2":
        for wL, wH in itertools.product(GRID, GRID):
            if matches(fast_profile(wL, wH, wH)):
                hits.append((wL, wH))
    else:
        for wL, wP, wB in itertools.product(GRID, GRID, GRID):
            if matches(fast_profile(wL, wP, wB)):
                hits.append((wL, wP, wB))
    return hits


def best_partial(model):
    """何課題まで同時に合わせられるか（最大の一致数）。"""
    best = 0
    combos = []
    if model == "M1":
        params = [(w, w, w) for w in GRID]
    elif model == "M2":
        params = [(a, b, b) for a, b in itertools.product(GRID, GRID)]
    else:
        params = list(itertools.product(GRID, GRID, GRID))
    for prm in params:
        s = signs(fast_profile(*prm))
        k = sum(s[t] == TARGET[t] for t in TARGET)
        if k > best:
            best, combos = k, [prm]
        elif k == best:
            combos.append(prm)
    return best, combos


def individual_corr(model, n=2000, sd=0.1, rng=RNG):
    def draw():
        return np.clip(rng.normal(BASE, sd, n), 0.05, 0.95)

    if model == "M1":
        w = draw()
        wL = wP = wB = w
    elif model == "M2":
        wL, wH = draw(), draw()
        wP = wB = wH
    else:
        wL, wP, wB = draw(), draw(), draw()
    # 個人ごとの課題の成績（T3・T4 は 1 人あたり少ない試行で測る: 測定誤差を含める）
    t1 = wL + rng.normal(0, 0.05, n)
    t2 = wL + rng.normal(0, 0.05, n)
    t3 = np.array([t3_hallucination(w, n=60, rng=rng) for w in wP])
    t4 = np.array([t4_draws(w, n=20, rng=rng) for w in wB])
    m = np.vstack([t1, t2, t3, t4])
    return np.corrcoef(m)


def main():
    import sys
    global DPRIME, REF, T3_TAB, T4_TAB
    if "--dprime" in sys.argv:
        DPRIME = float(sys.argv[sys.argv.index("--dprime") + 1])
        REF = profile(BASE, BASE, BASE)
        T3_TAB = {w: t3_hallucination(w) for w in GRID}
        print(f"(感度の確認: d' = {DPRIME})")
    print("基準 (w = 0.5) の成績")
    for k, v in REF.items():
        print(f"  {k}: {v:.3f}")
    print()
    print("格子の値ごとの T3（幻聴の率）・T4（ビーズの数）")
    for w in [0.2, 0.35, 0.5, 0.65, 0.8]:
        print(f"  w = {w:.2f}: T3 = {T3_TAB[w]:.3f}, T4 = {T4_TAB[w]:.2f}")
    print()
    for model in ["M1", "M2", "M3"]:
        hits = search(model)
        best, combos = best_partial(model)
        print(f"{model}: 4 課題すべての向きを再現する点 = {len(hits)} 個 / 最大の一致数 = {best}")
        if hits:
            arr = np.array(hits)
            print("  再現する範囲: 各つまみの最小〜最大 = "
                  + ", ".join(f"{arr[:, i].min():.2f}〜{arr[:, i].max():.2f}" for i in range(arr.shape[1])))
        else:
            ex = tuple(float(v) for v in combos[0])
            print(f"  最大一致の例: {ex}, 向き = {signs(fast_profile(*ex))}（目標 {TARGET}）")
    print()
    names = ["T1", "T2", "T3", "T4"]
    for model in ["M1", "M2", "M3"]:
        c = individual_corr(model)
        print(f"{model}: 課題間の相関（2000 人）")
        for i in range(4):
            print("  " + names[i] + " " + " ".join(f"{c[i, j]:+.2f}" for j in range(4)))


if __name__ == "__main__":
    main()
