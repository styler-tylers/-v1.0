"""第 6 回: Projekt Gutenberg-DE から本文を取得し、perception/data/<名前>.txt に保存する。

各章の本文（book-reader__chapter-content-wrapper の最初の 1 つ）だけを取り、脚注（span.footnote）は除く。
段落は 1 行に 1 つ、章の区切りは空行 2 つ。

使い方: python3 perception/fetch_texts.py
"""
import html
import os
import re
import time
import urllib.request
from html.parser import HTMLParser

BASE = "https://projekt-gutenberg.org/authors/{author}/books/{book}"
BOOKS = {
    # 名前: (作者, 本, 説明)
    "schreber": ("daniel-paul-schreber", "denkwuerdigkeiten-eines-nervenkranken",
                 "Schreber『ある神経病者の回想録』1903"),
    "bismarck": ("otto-von-bismarck", "gedanken-und-erinnerungen-band-1",
                 "Bismarck『思い出と回想』第 1 巻 1898（回想録）"),
    "may": ("karl-may", "mein-leben-und-streben",
            "Karl May『わが生涯と努力』1910（自伝）"),
    "haeckel": ("ernst-haeckel", "gott-natur-theophysis",
                "Haeckel『神‐自然』1914（世界観・宗教の論）"),
    "freud": ("sigmund-freud", "sigmund-freud-bruchstueck-einer-hysterie-analyse",
              "Freud『あるヒステリー分析の断片』1905（症例の記述）"),
    # 第 8 回: 宗教・神秘の対照
    "lorber": ("jakob-lorber", "robert-blum-im-jenseits-band-1",
               "Lorber『ロベルト・ブルム 彼岸にて』第 1 巻（1850 年代、「内なる声」の口述）"),
    "kerner": ("justinus-kerner", "die-seherin-von-prevorst",
               "Kerner『プレフォルストの女見者』1829"),
    "steiner": ("rudolf-steiner", "rudolf-steiner-die-philosophie-der-freiheit",
                "Steiner『自由の哲学』1894"),
    # 第 11 回: 声の体験の文章と再現の確かめ
    "hildegard": ("hildegard-von-bingen", "der-weg-der-welt",
                  "Hildegard von Bingen『Der Weg der Welt』（Scivias の抄訳、Lascar 訳 1929）"),
    "lorber2": ("jakob-lorber", "robert-blum-im-jenseits-band-2",
                "Lorber『ロベルト・ブルム 彼岸にて』第 2 巻"),
    # 第 14 回: 危機の手記と同じ作家の対照（nerval は本全体を取り、章で分ける）
    "strindberg_inferno": ("johan-august-strindberg", "inferno",
                           "Strindberg『Inferno』1897（Morgenstern 訳）"),
    "strindberg_beichte": ("johan-august-strindberg", "die-beichte-eines-thoren",
                           "Strindberg『Die Beichte eines Thoren』（1894 年の独訳）"),
    "nerval": ("gerard-de-nerval", "erzaehlungen",
               "Nerval『Erzählungen』（Wolfenstein 訳 1921。章 6・7 が Aurelia）"),
    # 第 20 回: ニーチェの最後の年（『道徳の系譜』は Projekt Gutenberg-DE に無いため、事前の記録どおり Jenseits を対照の主にする）
    "nietzsche_ecce": ("friedrich-wilhelm-nietzsche", "ecce-homo", "Nietzsche『Ecce Homo』1888"),
    "nietzsche_jenseits": ("friedrich-wilhelm-nietzsche", "jenseits-von-gut-und-boese",
                           "Nietzsche『Jenseits von Gut und Böse』1886"),
    # 第 22 回: 体系を持つ書き手の対照（事前の記録の候補のうち、Projekt Gutenberg-DE にあったもの）
    "sys_fichte": ("johann-gottlieb-fichte", "die-bestimmung-des-menschen", "Fichte『人間の使命』1800"),
    "sys_stirner": ("max-stirner", "der-einzige-und-sein-eigentum", "Stirner『唯一者とその所有』1844"),
    "sys_schleiermacher": ("friedrich-schleiermacher", "ueber-die-religion", "Schleiermacher『宗教について』1799"),
    "sys_hegel": ("georg-wilhelm-friedrich-hegel", "phaenomenologie-des-geistes", "Hegel『精神現象学』1807"),
    # 第 24 回: ゴッホの手紙
    "vangogh": ("vincent-van-gogh", "briefe", "van Gogh『Briefe』（独訳）"),
}
# 第 8 回: 語のベクトルを作る参照の本（比べる本と同じ作家を除き、1 作家 1 冊）
REFERENCE = {
    "ref_raabe": ("wilhelm-raabe", "unruhige-gaeste", "Raabe『落ち着かない客』1886"),
    "ref_storm": ("theodor-storm", "hans-und-heinz-kirch", "Storm『ハンスとハインツ・キルヒ』1882"),
    "ref_schnitzler": ("arthur-schnitzler", "arthur-schnitzler-der-weg-ins-freie", "Schnitzler『自由への道』1908"),
    "ref_simmel": ("georg-simmel", "hauptprobleme-der-philosophie", "Simmel『哲学の根本問題』1910"),
    "ref_huch": ("ricarda-huch", "die-romantik-i-bluethezeit-der-romantik", "Huch『ロマン派 I』1899"),
    "ref_rosegger": ("peter-rosegger", "der-gottsucher", "Rosegger『神を求める者』1883"),
    "ref_ganghofer": ("ludwig-ganghofer", "das-schweigen-im-walde", "Ganghofer『森の沈黙』1899"),
    "ref_hauptmann": ("gerhart-hauptmann", "atlantis", "Hauptmann『アトランティス』1912"),
    "ref_hmann": ("heinrich-mann", "der-untertan", "H. Mann『臣下』1914/18"),
    "ref_ebner": ("marie-von-ebner-eschenbach", "marie-von-ebner-eschenbach-das-gemeindekind", "Ebner-Eschenbach『村の子』1887"),
    "ref_suttner": ("bertha-von-suttner", "die-waffen-nieder", "Suttner『武器を捨てよ』1889"),
    "ref_boelsche": ("wilhelm-boelsche", "festlaender-und-meere-im-wechsel-der-zeiten", "Bölsche『時代の移り変わりの中の大陸と海』1913"),
    "ref_freytag": ("gustav-freytag", "erinnerungen-aus-meinem-leben", "Freytag『わが生涯の回想』1887"),
    "ref_wassermann": ("jakob-wassermann", "caspar-hauser-oder-die-traegheit-des-herzens", "Wassermann『カスパー・ハウザー』1908"),
    "ref_thoma": ("ludwig-thoma", "andreas-voest", "Thoma『アンドレアス・フェスト』1905"),
    "ref_salome": ("lou-andreas-salome", "ruth", "Andreas-Salomé『ルート』1895"),
}
BOOKS.update(REFERENCE)
OUT = os.path.join(os.path.dirname(__file__), "data")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "research-text-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8")


class ChapterText(HTMLParser):
    """最初の chapter-content-wrapper の中の段落を、脚注を除いて集める。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0          # wrapper の中での div の深さ
        self.inside = False
        self.done = False
        self.skip = 0           # 脚注の span の深さ
        self.paras, self.cur = [], []

    def handle_starttag(self, tag, attrs):
        if self.done:
            return
        cls = dict(attrs).get("class", "") or ""
        if not self.inside:
            if tag == "div" and "book-reader__chapter-content-wrapper" in cls:
                self.inside, self.depth = True, 1
            return
        if tag == "div":
            self.depth += 1
        if self.skip:
            if tag == "span":
                self.skip += 1
            return
        if tag == "span" and "footnote" in cls:
            self.skip = 1
        elif tag in ("p", "br", "h1", "h2", "h3", "h4"):
            self.flush()

    def handle_endtag(self, tag):
        if not self.inside or self.done:
            return
        if self.skip and tag == "span":
            self.skip -= 1
            return
        if tag in ("p", "h1", "h2", "h3", "h4"):
            self.flush()
        if tag == "div":
            self.depth -= 1
            if self.depth == 0:
                self.flush()
                self.done = True

    def handle_data(self, data):
        if self.inside and not self.done and not self.skip:
            self.cur.append(data)

    def flush(self):
        t = re.sub(r"\s+", " ", "".join(self.cur)).strip()
        if t:
            self.paras.append(t)
        self.cur = []


def chapters(author, book):
    idx = get(BASE.format(author=author, book=book))
    pat = re.escape(BASE.format(author=author, book=book)) + r"/chapter/(\d+)\""
    nums = sorted({int(n) for n in re.findall(pat, idx)})
    return nums


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (author, book, desc) in BOOKS.items():
        path = os.path.join(OUT, f"{name}.txt")
        if os.path.exists(path):
            print(f"{name}: 既にある（{path}）")
            continue
        nums = chapters(author, book)
        parts = []
        for n in nums:
            p = ChapterText()
            p.feed(get(BASE.format(author=author, book=book) + f"/chapter/{n}"))
            parts.append("\n".join(html.unescape(x) for x in p.paras))
            time.sleep(1.0)
        text = "\n\n\n".join(parts)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"{name}: {len(nums)} 章, {len(text.split())} 語 — {desc}")


if __name__ == "__main__":
    main()
