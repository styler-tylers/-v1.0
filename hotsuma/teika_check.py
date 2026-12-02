#!/usr/bin/env python3
"""ホツマツタヱのオ/ヲの書き分けを、定家仮名遣と歴史的仮名遣の両方と比べる。

定家仮名遣のお/をは、平安末〜鎌倉初めの京都のアクセントで決めたもの
（高く発音する音節を「を」、低い音節を「お」。大野晋 1950）。歴史的仮名遣（＝上代の区別）とは逆になる語がある。
その語でホツマツタヱがどちらに付くかを見れば、書き手がどちらの伝統に立っていたかが分かる。

語の表の出典:
  定家『下官集』「嫌文字事」と、定家自筆本『拾遺愚草』の仮名遣のうち、歴史的仮名遣と異なるもの
  （水垣久「定家仮名遣と歴史的仮名遣」 http://www.asahi-net.or.jp/~sg2h-ymst/yamatouta/teika/text/rep02.xhtml ）
  ※ 行阿『仮名文字遣』（1363 以降）は、アクセントの変化で定家と違う語がある。近世に「定家仮名遣」として
    流布したのは行阿系なので、本来はそちらとも比べたい（未入手）。

使い方:
    python3 hotsuma/teika_check.py               # 表
    python3 hotsuma/teika_check.py --show 5      # 例の行を多めに
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / "data" / "mikai_kana.json"

# い/ゐ/ひ・え/ゑ/へ で定家に特有の書き方（『下官集』）: (語, 定家, 歴史的, 正規表現)
WORDS_IE = [
    ("故", "ヘ", "ヱ", r"ユ([ヘエヱ])(?=[ニノ]|$)"),
    ("終に", "ヰ", "ヒ", r"^ツ([ヒイヰ])ニ"),
    ("老い", "ヰ", "イ", r"[オヲ]([ヒイヰ])(?=[ヌテシ])"),
    ("植う", "ヘ", "ヱ", r"(?<![ノ])ウ([ヘエヱ])(?=[テオヲク])"),
    ("備ふ", "エ", "ヘ", r"ソナ([ヘエヱ])"),
    ("報い", "ヒ", "イ", r"ムク([イヰヒ])"),
]

# ヲ の意味の偏り: 歴史的仮名遣で「お」でも目上・尊いものは ヲ、「を」でも そうでないものは オ になるか
MEANING = [
    ("親・祖（おや）", "お", "目上", r"(?:^|(?<=[ノガニモハ]))([オヲ])ヤ(?=[ノニハモガトカコ]|$)"),
    ("翁（おきな）", "お", "目上", r"([オヲ])キナ"),
    ("御（おほん・おん）", "お", "尊敬", r"([オヲ])ン(?=[カタキミ])"),
    ("臣（おみ）", "お", "目上", r"(?:^|(?<=[ノガニモハ]))([オヲ])ミ(?=[ノニハモガトコ]|$)"),
    ("治む（をさむ）", "を", "統治", r"([オヲ])サ[ムメマ]"),
    ("教ふ（をしふ）", "を", "統治", r"([オヲ])シ[ヘヱエ](?!ラ)"),
    ("男子（をのこ）", "を", "男", r"(?:^|(?<=[ノガニモハ]))([オヲ])ノコ(?!ロ)"),
    ("乙女（をとめ）", "を", "女", r"([オヲ])トメ"),
    ("岡（をか）", "を", "その他", r"([オヲ])カ(?=[ノニ])"),
]

# (語, 定家, 歴史的, 正規表現（[オヲ] の位置を一つだけ () で囲む）)
# 定家と歴史的が違う語だけ。語の境目が分からないので、取り違えの少ない形に絞る。
WORDS = [
    # 定家「を」・歴史的「お」
    ("行ふ", "ヲ", "オ", r"([オヲ])コナ[フヒハヘイ]"),
    ("抑ふ", "ヲ", "オ", r"([オヲ])サ[フヘエヱ](?=[ルテシ])"),
    ("押し並ぶ・押し込む", "ヲ", "オ", r"([オヲ])シ(?:ナ[ベヘ]|コ[ムメ])"),
    ("遅し", "ヲ", "オ", r"([オヲ])ソ[シクキケ](?!レ)"),
    ("怠る", "ヲ", "オ", r"([オヲ])コタ[ルリラレ]"),
    ("訪る", "ヲ", "オ", r"([オヲ])ト[ツヅ][ルレ]"),
    ("己", "ヲ", "オ", r"([オヲ])ノ(?:レ|ヅカ|ツカ)"),
    ("帯", "ヲ", "オ", r"([オヲ])ビ(?=[ノハヲオモニ])"),
    ("重し", "ヲ", "オ", r"([オヲ])モ[シキク](?=[ノハテモヲオニ])"),
    ("及ぶ", "ヲ", "オ", r"([オヲ])ヨ[ブビバベボ]"),
    ("愚か", "ヲ", "オ", r"([オヲ])ロカ"),
    ("音羽", "ヲ", "オ", r"([オヲ])トハヤマ"),
    ("遠し", "ヲ", "ホ", r"(?:^|(?<=[ハモニノ]))ト([オヲホ])(?=[シクキケ])"),
    ("猶", "ヲ", "ホ", r"(?:^|(?<=[ハモニノ]))ナ([オヲホ])(?=[モサ])"),
    # 定家「お」・歴史的「を」
    ("惜しむ", "オ", "ヲ", r"([オヲ])シ[ムミメマ](?=[ラテシノハ]|$)"),
    ("尾上", "オ", "ヲ", r"([オヲ])ノ[ヘエ](?=[ノニ])"),
    ("男", "オ", "ヲ", r"([オヲ])トコ"),
    ("尾花", "オ", "ヲ", r"([オヲ])[ハバ]ナ(?=[ノハモ])"),
    ("拝む", "オ", "ヲ", r"([オヲ])ガ[ムミメマ]"),  # ヲカミ（男神）を除くため濁点のガだけ
    ("治む", "オ", "ヲ", r"([オヲ])サ[ムメマ]"),
    ("通す・通る", "オ", "ホ", r"(?<![コ])ト([オヲホ])[スサシセルリレラ]"),
    ("青", "オ", "ヲ", r"ア([オヲ])(?=[キイヒクバハ])"),
]


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    return [(n, re.sub(r"[\s　]+", " ", d[a][n][0]).strip()) for a in sorted(d) for n in sorted(d[a])]


def count(rows, pat):
    c, ex = Counter(), {}
    for n, t in rows:
        for half in t.split(" "):
            for m in re.finditer(pat, half):
                c[m.group(1)] += 1
                ex.setdefault(m.group(1), []).append(f"{n} {t}")
    return c, ex


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=str(DEFAULT))
    ap.add_argument("--show", type=int, default=2)
    a = ap.parse_args()
    rows = load(a.file)

    # 一語ごとに、いちばん多い書き方が 定家・歴史的 のどちらと一致するかで分ける。
    # オ は現代の発音どおりの書き方でもあるので、「発音どおり」の列も付ける。
    groups = Counter()
    tally = Counter()
    print(f"{'語':<14}{'定家':<4}{'歴史的':<5}{'オ':>4}{'ヲ':>4}{'ホ':>4}  多い書き方の一致  例")
    for head, teika, hist, pat in WORDS:
        c = Counter()
        ex = {}
        for n, t in rows:
            for half in t.split(" "):  # 語は 5 音・7 音の句をまたがない
                for m in re.finditer(pat, half):
                    k = m.group(1)
                    c[k] += 1
                    ex.setdefault(k, []).append(f"{n} {t}")
        tot = sum(c.values())
        if not tot:
            print(f"{head:<14}{teika:<4}{hist:<5}{'―':>4}")
            continue
        top = c.most_common(1)[0][0]
        lab = ("定家" if top == teika else "歴史的" if top == hist else "どちらでもない") + ("・発音どおり" if top == "オ" else "")
        groups[lab] += 1
        for k, v in c.items():
            tally["定家" if k == teika else "歴史的" if k == hist else "どちらでもない"] += v
        examples = " / ".join(e for k in ("オ", "ヲ", "ホ") for e in ex.get(k, [])[: a.show])
        print(f"{head:<14}{teika:<4}{hist:<5}{c['オ']:>4}{c['ヲ']:>4}{c['ホ']:>4}  {lab:<12}  {examples}")
    n = sum(tally.values())
    print(f"\n例の数 {n}: 定家と一致 {tally['定家']}（{tally['定家'] / n:.0%}）"
          f"  歴史的と一致 {tally['歴史的']}（{tally['歴史的'] / n:.0%}）"
          f"  どちらでもない {tally['どちらでもない']}（{tally['どちらでもない'] / n:.0%}）")
    print("語の数（多い書き方で分類）:", dict(groups))

    print("\n― い/ゐ/ひ・え/ゑ/へ で定家に特有の書き方 ―")
    for head, teika, hist, pat in WORDS_IE:
        c, ex = count(rows, pat)
        print(f"{head:<8}定家 {teika}  歴史的 {hist}  " + "  ".join(f"{k} {v}" for k, v in c.most_common())
              + "   " + " / ".join(e for k in c for e in ex[k][:1]))

    print("\n― ヲ の意味の偏り（目上・尊敬・統治・男 か、そうでないか）―")
    for head, hist, sem, pat in MEANING:
        c, ex = count(rows, pat)
        print(f"{head:<14}歴史的 {hist}  {sem:<4}  オ {c['オ']:>4}  ヲ {c['ヲ']:>4}   "
              + " / ".join(e for k in "オヲ" for e in ex.get(k, [])[:1]))


if __name__ == "__main__":
    main()
