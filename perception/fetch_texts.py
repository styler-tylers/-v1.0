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
}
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
