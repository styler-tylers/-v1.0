#!/usr/bin/env python3
"""ホツマツタヱの通行のカナ読みを、日本語の音韻の歴史と照らし合わせる。

入力: 全行のカナ読み（JSON, {aya: {行番号: [カナ, 画像URL]}}）
      既定は hotsuma/data/mikai_kana.json（朝倉未魁サイトの各行画像の alt 属性から集めたもの）

検査:
  1. 音の目録: アワウタ（1アヤ 13〜16 行）の 48 音と、いろは 47 字 + ン とを比べる
  2. 撥音 ン: 上代語にない音。どこにどれだけ出るか（推量の -ラン・-ナン など）
  3. オ/ヲ・イ/ヰ・エ/ヱ: 上代・平安初期に区別されていた音を、語ごとに正しく書き分けているか
     （判定の基準は歴史的仮名遣い＝平安初期までの区別。上代の万葉仮名と一致する語だけを選んだ）
  4. 語中のハ行: ハ行転呼（11 世紀ごろ、語中の /p→ɸ/ が /w/ になる）の後の形が出るか

使い方:
    python3 hotsuma/phonology_check.py
    python3 hotsuma/phonology_check.py --file path/to/kana.json --show 5
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / "data" / "mikai_kana.json"

IROHA = "イロハニホヘトチリヌルヲワカヨタレソツネナラムウヰノオクヤマケフコエテアサキユメミシヱヒモセス"

# 3. 語の表: (見出し, 歴史的仮名遣い, 正しい書き方の正規表現, 誤った書き方の正規表現)
#   歴史的仮名遣いは上代の万葉仮名の区別と一致する語に限る。
#   語の境目が分からないので、取り違えが起きにくい長めの形で数える。
LEXICON = [
    # --- 歴史的に「お」（ア行）---
    ("翁", "おきな", r"オキナ", r"ヲキナ"),
    ("思ふ", "おもふ", r"オモ[ハヒフヘホイウエヱオヲワ]", r"ヲモ[ハヒフヘホイウエヱオヲワ]"),
    ("恐る", "おそる", r"オソ[レル]", r"ヲソ[レル]"),
    ("大（おほ）", "おほ", r"オ[ホオ](?=[キミヤナカクタヒモ])", r"ヲ[ホヲ](?=[キミヤナカクタヒモ])"),
    ("御（おん）", "おほん/おん", r"オン(?=[カミタキ])", r"ヲン(?=[カミタキ])"),
    ("己", "おのれ", r"オノレ", r"ヲノレ"),
    ("臣", "おみ", r"(?<![カタナハマヤラワ])オミ(?=[ノニヲオ])", r"(?<![カタナハマヤラワ])ヲミ(?=[ノニヲオ])"),
    ("落つ", "おつ", r"オツ[ルレ]", r"ヲツ[ルレ]"),
    ("鬼", "おに", r"オニ(?=[ノヲオモ])", r"ヲニ(?=[ノヲオモ])"),
    # --- 歴史的に「を」（ワ行）---
    ("教ふ", "をしふ", r"[オヲ]シ[ヘヱエ]", None),  # 下で特別扱い
    ("治む", "をさむ", r"ヲサ[ムメマ]", r"オサ[ムメマ]"),
    ("男", "をとこ", r"ヲトコ", r"オトコ"),
    ("乙女", "をとめ", r"ヲトメ", r"オトメ"),
    ("終る", "をはる", r"ヲ[ハワ][ルリレラ]", r"オ[ハワ][ルリレラ]"),
    ("惜し", "をし", r"ヲシ[ムミメ]", r"オシ[ムミメ]"),
    ("岡", "をか", r"ヲカ(?=[ノニ])", r"オカ(?=[ノニ])"),
    # --- イ/ヰ ---
    ("五（いつ）", "いつ", r"イツ(?=[ツトクチ])", r"ヰツ(?=[ツトクチ])"),
    # --- エ/ヱ ---
    ("声", "こゑ", r"コヱ", r"コエ"),
    ("末", "すゑ", r"スヱ", r"スエ"),
    ("故", "ゆゑ", r"ユヱ", r"ユエ"),
    ("植う", "うゑ", r"ウヱ[テシル]", r"ウエ[テシル]"),
]

# 3b. エ段の三つの音: 上代には /e/（ア行）・/je/（ヤ行）・/we/（ワ行）が別の音だった。
#     ヲシテの「ヱ」は字の形の上でヤ行（内藤 2019）。本物の上代の文字なら、
#     ヤ行の語（見え・消え）は ヱ、ワ行の語（声・末）は ヤ行とも ア行とも違う字になるはず。
#     (見出し, 上代の音, 語の正規表現（エ段の字を [エヱ] にしたもの）)
E3 = [
    ("見え", "je", r"ミ([エヱ])(?=[テシヌズタルレケ])"),
    ("消え", "je", r"キ([エヱ])(?=[テシヌズタルレ])"),
    ("越え", "je", r"(?<!ノ)コ([エヱ])(?=[テシタルレ])"),
    ("絶え", "je", r"タ([エヱ])(?=[テシヌズタルレ])"),
    ("燃え", "je", r"モ([エヱ])(?=[テシタルレ])"),
    ("栄え", "je", r"サカ([エヱ])"),
    ("声", "we", r"コ([エヱ])(?=[ノニヲオモハガワ])"),
    ("末", "we", r"ス([エヱ])(?=[ノニヲオモハマ])"),
    ("故", "we", r"ユ([エヱ])(?=[ニノ]|$)"),
    ("植う・据う", "we", r"(?:ウ|ス)([エヱ])(?=[テシ])"),
    ("得", "e", r"(?<![コスユウシミキタモカ])([エヱ])(?=テ)"),
]

# 4. 語中ハ行: (見出し, 歴史的仮名遣いの形, 転呼後の形)
HA_PAIRS = [
    ("祝ふ", r"イハ[ヒフヘ]", r"イワ[ヒイフウヘエ]"),
    ("曰く", r"イハク", r"イワク"),
    ("齢", r"ヨハヒ", r"ヨワ[ヒイ]"),
    ("伝はる", r"ツタハ[ルリ]", r"ツタワ[ルリ]"),
    ("麗し", r"ウルハシ", r"ウルワシ"),
    ("幸ひ", r"サイハ[ヒイ]", r"サイワ[ヒイ]"),
    ("長らふ", r"ナカラ[ヘフ]", r"ナカラ[エヱウ]"),
    ("帰る", r"カヘ[ルリレラ]", r"カ[エヱ][ルリレラ]"),
    ("考ふ", r"カンカ[ヘフ]|カムカ[ヘフ]", r"カンカ[エヱ]|カムカ[エヱ]"),
    ("顔", r"カホ", r"カヲ|カオ"),
    ("岩（いは）", r"イハ(?=[ノニヤホ])", r"イワ(?=[ノニヤホ])"),
    ("川", r"(?<![イヨ])カハ(?=[ノニ])", r"(?<![イヨ])カワ(?=[ノニ])"),
]


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    rows = []
    for aya in sorted(d):
        for n in sorted(d[aya]):
            rows.append((n, d[aya][n][0]))
    return rows


def clean(s):
    return re.sub(r"[\s　]+", " ", s).strip()


def count(rows, pat):
    if not pat:
        return 0, []
    hits = [(n, t) for n, t in rows for _ in re.finditer(pat, t.replace(" ", "").replace("　", ""))]
    return len(hits), hits


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=str(DEFAULT))
    ap.add_argument("--show", type=int, default=3, help="例として出す行の数")
    a = ap.parse_args()
    rows = [(n, clean(t)) for n, t in load(a.file)]
    text = "".join(t.replace(" ", "") for _, t in rows)
    print(f"行数 {len(rows)}  文字数 {len(text)}\n")

    # 1. 音の目録
    awa = "".join(t for n, t in rows if n in ("01-013", "01-014", "01-015", "01-016")).replace(" ", "")
    print("1. アワウタ:", awa, f"({len(awa)} 音)")
    print("   いろは 47 + ン との差（アワウタにだけある）:", set(awa) - set(IROHA + "ン") or "なし")
    print("   （いろは + ン にだけある）:", set(IROHA + "ン") - set(awa) or "なし")
    base = Counter(c for c in text if "ァ" <= c <= "ヶ")
    print("   本文に出る基本のカナ（濁点を除く）で、アワウタにないもの:",
          sorted(set(re.sub("[ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ]",
                            lambda m: chr(ord(m.group()) - 1), "".join(base))) - set(awa)) or "なし")
    print()

    # 2. 撥音
    n_n = text.count("ン")
    print(f"2. 撥音 ン: {n_n} 回（全文字の {n_n / len(text):.2%}）")
    endings = Counter()
    for n, t in rows:
        for half in t.split(" "):
            m = re.search(r"(.ン)$", half)
            if m:
                endings[m.group(1)] += 1
    print("   句末の 〜ン（推量の む→ん など）上位:", endings.most_common(8))
    mu = Counter()
    for n, t in rows:
        for half in t.split(" "):
            m = re.search(r"(.ム)$", half)
            if m:
                mu[m.group(1)] += 1
    print("   句末の 〜ム 上位:", mu.most_common(8))
    print()

    # 3. 書き分け
    print("3. オ/ヲ・イ/ヰ・エ/ヱ の書き分け（歴史的仮名遣い＝上代の区別との一致）")
    print(f"   {'語':<10}{'歴史的':<10}{'一致':>5}{'不一致':>7}  不一致の例")
    tot_ok = tot_ng = 0
    for head, hist, ok, ng in LEXICON:
        if head == "教ふ":
            ok_n, ok_h = count(rows, r"ヲシ[ヘ]")
            ng_n, ng_h = count(rows, r"オシ[ヘヱエ]|ヲシ[ヱエ]")
        else:
            ok_n, ok_h = count(rows, ok)
            ng_n, ng_h = count(rows, ng)
        if ok_n + ng_n == 0:
            continue
        tot_ok += ok_n
        tot_ng += ng_n
        ex = " / ".join(f"{n} {t}" for n, t in ng_h[: a.show])
        print(f"   {head:<10}{hist:<10}{ok_n:>5}{ng_n:>7}  {ex}")
    print(f"   合計: 一致 {tot_ok}  不一致 {tot_ng}")
    end_o = sum(1 for _, t in rows for h in t.split(" ") if h.endswith("オ"))
    end_wo = sum(1 for _, t in rows for h in t.split(" ") if h.endswith("ヲ"))
    print(f"   句末の オ {end_o} 回 / ヲ {end_wo} 回（多くは助詞「を」。上代では助詞は /wo/＝ヲ）")
    print()

    # 3b. エ段
    print("3b. エ段の三つの音（上代の /e/・/je/・/we/）を ヲシテ の エ・ヱ がどう書くか")
    agg = Counter()
    for head, snd, pat in E3:
        c = Counter()
        for n, t in rows:
            for m in re.finditer(pat, t.replace(" ", "").replace("　", "")):
                c[m.group(1)] += 1
        if c:
            agg[(snd, "エ")] += c["エ"]
            agg[(snd, "ヱ")] += c["ヱ"]
            print(f"   {head:<10}上代 /{snd}/  エ {c['エ']:>4}  ヱ {c['ヱ']:>4}")
    for snd in ("e", "je", "we"):
        print(f"   /{snd}/ の語の合計: エ {agg[(snd, 'エ')]}  ヱ {agg[(snd, 'ヱ')]}")
    print()

    # 4. 語中ハ行
    print("4. 語中のハ行（歴史的な形 / ハ行転呼の後の形）")
    for head, old, new in HA_PAIRS:
        o, _ = count(rows, old)
        w, wh = count(rows, new)
        if o + w == 0:
            continue
        ex = " / ".join(f"{n} {t}" for n, t in wh[: a.show])
        print(f"   {head:<8} ハ行 {o:>4}  転呼後 {w:>4}  {ex}")


if __name__ == "__main__":
    main()
