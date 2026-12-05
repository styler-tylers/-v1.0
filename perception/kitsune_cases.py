"""第 9 回: 『狐憑病新論』（門脇真枝 1902）の症例の表（113 例）を符号化し、事前の記録の問いを調べる。

入力: perception/kitsune_cases.tsv（原本の画像から起こしたもの。患者の姓は起こしていない）
事前の記録: notes/2026-12-03 知覚の違い 第9回の事前の記録（狐憑病新論の症例の表）.md

起こしたときに新字に直した字があるため、符号の語は旧字と新字の両方を含める。

使い方: python3 perception/kitsune_cases.py         # 第 9 回
      python3 perception/kitsune_cases.py --r12   # 第 12 回（遺伝と名づけ）
"""
import collections
import csv
import math
import os
import re
import sys

PATH = os.path.join(os.path.dirname(__file__), "kitsune_cases.tsv")

# 事前の記録の語（旧字）＋新字
CODES = {
    "幻覚": r"幻聽|幻聴|幻視|幻覺|幻覚|妄覺|妄覚|錯覺|錯覚|幻嗅|幻味|幻觸|幻触",
    "妄想": r"妄想",
    "本人分裂": r"本人分裂|自家本人",
    "感情": r"恐怖|悲哀|沈鬱|發揚|発揚|憤怒|驚愕",
    # 「精神」の「神」は宗教ではないので除く（事前の記録からの変更。問い 3 は記述のみ）
    "宗教": r"祈禱|祈祷|加持|(?<!精)神|佛|仏|稲荷|參詣|参詣|墓參|墓参",
    "狐を見る": (r"(幻視|錯視|錯覚|錯覺|妄覚|妄覺|幻覚|幻覺|幻聴|幻聽)\([^)]*狐"
                 r"|狐ヲ(見ル|幻視|妄覚|妄覺)|狐幻視|幻視狐|幻視 狐"),
}
# 感度の確かめ: 「錯視」を幻覚に含める（事前の記録の語には無い）
HALLU_WIDE = CODES["幻覚"] + r"|錯視"


def load():
    with open(PATH, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def code(row, pats=CODES):
    return {k: bool(re.search(p, row["摘要"])) for k, p in pats.items()}


def fisher(a, b, c, d):
    """2×2 表 [[a, b], [c, d]] のフィッシャーの正確検定（両側）。"""
    r1, c1, n = a + b, a + c, a + b + c + d

    def logp(x):
        return (math.lgamma(r1 + 1) - math.lgamma(x + 1) - math.lgamma(r1 - x + 1)
                + math.lgamma(n - r1 + 1) - math.lgamma(c1 - x + 1)
                - math.lgamma(n - r1 - c1 + x + 1) - math.lgamma(n + 1)
                + math.lgamma(c1 + 1) + math.lgamma(n - c1 + 1))

    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    p0 = logp(a)
    return min(1.0, sum(math.exp(logp(x)) for x in range(lo, hi + 1) if logp(x) <= p0 + 1e-9))


def table(rows, in_a, label_a, label_b):
    A = [r for r in rows if in_a(r)]
    B = [r for r in rows if not in_a(r)]
    a = sum(r["転帰"] == "全治" for r in A)
    c = sum(r["転帰"] == "全治" for r in B)
    p = fisher(a, len(A) - a, c, len(B) - c)
    print(f"  {label_a}: 全治 {a}/{len(A)} ({a / len(A):.0%})   {label_b}: 全治 {c}/{len(B)} ({c / len(B):.0%})   p = {p:.3f}")
    return p


def main():
    rows = load()
    for r in rows:
        r["印"] = code(r)
    known = [r for r in rows if r["転帰"] != "不明"]
    print(f"症例 {len(rows)}（転帰が不明 {len(rows) - len(known)}）\n")

    print("転帰の内訳:", dict(collections.Counter(r["転帰"] for r in rows)))
    print("\n病名ごとの全治の率:")
    by = collections.defaultdict(list)
    for r in rows:
        by[r["病証"]].append(r)
    for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        z = sum(r["転帰"] == "全治" for r in v)
        print(f"  {k:<5} {len(v):>3} 例  全治 {z:>2} ({z / len(v):.0%})")

    print("\n問い 1（予想: 偏執狂の全治の率はほかより低い）")
    table(rows, lambda r: r["病証"] == "偏執狂", "偏執狂", "ほか")
    print(" 不明を除く:")
    table(known, lambda r: r["病証"] == "偏執狂", "偏執狂", "ほか")

    print("\n印の数:", {k: sum(r["印"][k] for r in rows) for k in CODES})
    hal = [r for r in rows if r["印"]["幻覚"]]
    delo = [r for r in rows if r["印"]["妄想"] and not r["印"]["幻覚"]]
    neither = [r for r in rows if not r["印"]["妄想"] and not r["印"]["幻覚"]]
    print(f"幻覚あり {len(hal)}、妄想だけ {len(delo)}、どちらも無し {len(neither)}")

    print("\n問い 2（予想: 幻覚の印がある例は、妄想の印だけの例より全治の率が高い）")
    sub = hal + delo
    table(sub, lambda r: r["印"]["幻覚"], "幻覚あり", "妄想だけ")
    print(" 不明を除く:")
    table([r for r in sub if r["転帰"] != "不明"], lambda r: r["印"]["幻覚"], "幻覚あり", "妄想だけ")
    print(" 感度（錯視も幻覚に含める）:")
    wide = dict(CODES, 幻覚=HALLU_WIDE)
    for r in rows:
        r["広"] = code(r, wide)
    sub2 = [r for r in rows if r["広"]["幻覚"] or r["広"]["妄想"]]
    table(sub2, lambda r: r["広"]["幻覚"], "幻覚あり", "妄想だけ")

    print("\n問い 3（記述）: 宗教の印、狐を見るの印、本人分裂の印の病名ごとの数")
    for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        rel = sum(r["印"]["宗教"] for r in v)
        fox = sum(r["印"]["狐を見る"] for r in v)
        hl = sum(r["印"]["幻覚"] for r in v)
        print(f"  {k:<5} {len(v):>3} 例  宗教 {rel:>2}  狐を見る {fox:>2}  幻覚 {hl:>2}")
    print("  本人分裂の例:", [r["番号"] for r in rows if r["印"]["本人分裂"]])
    print("  宗教の印の例:", [r["番号"] for r in rows if r["印"]["宗教"]])

    print("\n予想 3（第二表との比べ）")
    both = sum(r["印"]["幻覚"] and r["印"]["妄想"] for r in rows)
    honly = sum(r["印"]["幻覚"] and not r["印"]["妄想"] for r in rows)
    print(f"  記述の語から: 幻覚だけ {honly}、妄想だけ {len(delo)}、両方 {both}、どちらも無し {len(neither)}、本人分裂 {sum(r['印']['本人分裂'] for r in rows)}")
    print("  門脇の第二表: 情調 13、主に妄覚 36、主に妄想 54、妄覚妄想共 6、本人分裂 3、感染 1")
    # 周囲から狐憑きとされた例（第二表の「感染」に近い記述）
    print("  周囲から狐憑きとされた・祈祷のあとに生じた例:",
          [r["番号"] for r in rows if re.search(r"周囲|周圍|祈祷|祈禱|ツケラル|加持", r["摘要"])])

    print("\n事後の記述（事前の記録に無い）: 病名と転帰の全体（全治 / それ以外）")
    for grp, names in [("一時的とされる状態（躁狂・臓躁狂・中酒狂）", {"躁狂", "臓躁狂", "中酒狂"}),
                       ("器質の病（麻痺狂・老耄狂・脳梅毒・癲癇狂・続発痴狂）", {"麻痺狂", "老耄狂", "脳梅毒", "癲癇狂", "続発痴狂"})]:
        v = [r for r in rows if r["病証"] in names]
        z = sum(r["転帰"] == "全治" for r in v)
        print(f"  {grp}: 全治 {z}/{len(v)} ({z / len(v):.0%})")


LABELED = r"周囲|周圍|祈祷|祈禱|ツケラル|加持"  # 第 9 回で定めた「名づけ」の語


def round12():
    """第 12 回: 事前の記録（第12回の事前の記録（狐憑病新論の遺伝と名づけ））の問い。"""
    rows = load()
    her = [r["遺伝"] not in ("不明", "無シ", "ナシ") for r in rows]
    n = sum(her)
    print(f"予想 1: 遺伝あり {n}/{len(rows)} = {n / len(rows):.1%}（門脇 63.7%）")
    known = [r for r in rows if r["遺伝"] != "不明"]
    k = sum(r["遺伝"] not in ("無シ", "ナシ") for r in known)
    print(f"  （事後: 遺伝の欄が不明の例を除くと {k}/{len(known)} = {k / len(known):.1%}）")

    print("\n予想 2: 名づけの例とほかの例の全治の率")
    lab = lambda r: bool(re.search(LABELED, r["摘要"]))
    print("  名づけの例:", [r["番号"] for r in rows if lab(r)])
    table(rows, lab, "名づけ", "ほか")
    print("  転帰の内訳（名づけ）:", dict(collections.Counter(r["転帰"] for r in rows if lab(r))))
    print("  事後: 名づけの例の病名:", dict(collections.Counter(r["病証"] for r in rows if lab(r))))

    print("\n予想 3（記述）: 病名ごとの遺伝ありの割合")
    by = collections.defaultdict(list)
    for r in rows:
        by[r["病証"]].append(r)
    for g, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        h = sum(r["遺伝"] not in ("不明", "無シ", "ナシ") for r in v)
        print(f"  {g:<5} {len(v):>3} 例  遺伝あり {h:>2} ({h / len(v):.0%})")
    print("\n事後の記述: 遺伝の中身（語を含む例の数）")
    for w in ["狂", "酒", "卒中", "神経", "癇", "梅毒"]:
        print(f"  {w}: {sum(w in r['遺伝'] for r in rows)}")
    print("\n事後の記述: 遺伝ありと全治")
    table(rows, lambda r: r["遺伝"] not in ("不明", "無シ", "ナシ"), "遺伝あり", "遺伝なし・不明")


if __name__ == "__main__":
    round12() if "--r12" in sys.argv else main()
