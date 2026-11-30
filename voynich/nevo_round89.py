#!/usr/bin/env python3
"""nēvo による解析 第 89 巡: N254（生物の頁の `-dy` と、行の置かれ方）。第 293 節の事前の登録どおり。

    python3 voynich/nevo_round89.py
"""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus, ivtff  # noqa: E402
from nevo_round88 import fisher_two, isdy  # noqa: E402

HERE = Path(__file__).resolve().parent


def main():
    args = corpus.make_parser("").parse_args([]); args.locus = "P"
    _, lines = corpus.load_lines(args)
    opts = corpus.word_options(args)
    meta = {ln.page.name: (ln.page.get("H"), ln.page.get("I")) for ln in lines}
    bio = {p for p, (h, i) in meta.items() if h == "2" and i == "B"}
    typ = {}
    for line in open(HERE / "data" / "ZL3b-n.txt", encoding="utf-8", errors="replace"):
        m = re.match(r"<(f\d+[rv]\d*)\.(\d+),(.)(P\w)>\s*(.*)", line)
        if m and m.group(1) in bio:
            typ[(m.group(1), m.group(2))] = (m.group(4), "<->" in m.group(5) or "<~>" in m.group(5))
    groups = defaultdict(list); rows = []
    for k, ln in enumerate(lines):
        if ln.page.name not in bio:
            continue
        ws = ivtff.words(ln.raw, opts)
        if not ws:
            continue
        t, intr = typ.get((ln.page.name, ln.number), (ln.locus_type, False))
        g = "(1) P0・割り込み無し" if t == "P0" and not intr else "(2) P0・行の中に割り込み" if t == "P0" else "(3) P1（絵のための字下げ）" if t == "P1" else "(4) Pb（浮かんだ塊）" if t == "Pb" else f"その他 {t}"
        groups[g] += ws
        nxt = lines[k + 1] if k + 1 < len(lines) else None
        last = "<$>" in ln.raw or nxt is None or nxt.page.name != ln.page.name or "<%>" in nxt.raw
        rows.append((ln.page.name, ws, last, g))
    base = groups["(1) P0・割り込み無し"]; b1 = sum(map(isdy, base))
    print("=== N254 生物の頁（書き手 2, 19 頁）===")
    for g in sorted(groups):
        ws = groups[g]; a = sum(map(isdy, ws))
        p = "" if g.startswith("(1)") else f"  (1) との Fisher 両側 p {fisher_two(a, len(ws) - a, b1, len(base) - b1):.4g}"
        print(f"  {g:<22} {len(ws):>5} 語  dy {a / max(1, len(ws)):.1%}{p}")
    print("=== 記述: 第 288 節の短い行の印 ===")
    c = Counter()
    for p in sorted(bio):
        ls = [(ws, last, g) for q, ws, last, g in rows if q == p]
        med = np.median([len(ws) for ws, _, _ in ls])
        for ws, last, g in ls:
            if not last and len(ws) < 0.6 * med:
                c[g] += 1
    for g, n in c.most_common():
        print(f"  {g:<22} {n} 行")
    if not any(k is not None for k in typ):
        print("（印が読めていない）")


if __name__ == "__main__":
    main()
