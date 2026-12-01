"""N255（第 295 節）: f73v を高い解像度で升に分け、40 升を無作為に選んで、なぞり直しの判定のページを作る。

    python3 voynich/build_f73v_page.py <f73v の画像（1006207.jpg, 幅 2979）> voynich/notes/html/retrace_template.html <出力 html> <升の表 json>
"""
import base64, io, json, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

IMG, TPL, OUT, KEY = map(Path, sys.argv[1:5])


def main():
    im = Image.open(IMG).convert("RGB"); W, H = im.size
    a = np.asarray(im, float) / 255
    L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    mx, mn = a.max(2), a.min(2); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    parch = np.percentile(L, 80); ink = L < 0.75 * parch
    T = int(0.04 * W); tiles = []
    for y in range(0, H - T, T):
        for x in range(0, W - T, T):
            if x < 0.15 * W or x + T > 0.85 * W or y < 0.10 * H or y + T > 0.90 * H:
                continue
            l = L[y:y + T, x:x + T]; k = ink[y:y + T, x:x + T]; f = k.mean()
            if f < 0.03 or f > 0.25 or np.percentile(l, 80) < 0.6 * parch or (l < 0.25 * parch).mean() >= 0.01:
                continue
            if k.mean(0).max() > 0.70 or k.mean(1).max() > 0.70:
                continue
            s = sat[y:y + T, x:x + T][k]
            if (s > 0.4).mean() >= 0.30:
                continue
            v = np.sort(l[k])
            tiles.append(dict(x=x, y=y, T=T, dark=float((parch - v[: max(1, len(v) // 10)].mean()) / parch), gray=float(s.mean())))
    rng = random.Random(2043)
    pick = rng.sample(tiles, 40)
    pub, key = [], []
    for n, t in enumerate(pick, 1):
        x0, y0 = t["x"] - T, t["y"] - T
        z = im.crop((x0, y0, x0 + 3 * T, y0 + 3 * T)).resize((540, 540), Image.LANCZOS)
        ImageDraw.Draw(z).rectangle([180, 180, 360, 360], outline=(31, 95, 168), width=3)
        buf = io.BytesIO(); z.save(buf, "JPEG", quality=85)
        tid = f"t{n:02d}"
        pub.append(dict(id=tid, img="data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()))
        key.append(dict(id=tid, **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in t.items()}))
    KEY.write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    html = TPL.read_text(encoding="utf-8").replace("__DATA__", json.dumps(pub))
    R = [("<title>なぞり直しの目隠し判定</title>", "<title>射手座の頁のなぞり直し</title>"),
         ("<h1>なぞり直しの目隠し判定</h1>", "<h1>射手座の頁のなぞり直し</h1>"),
         ("本文の頁から、小さな升を 40 個選びました。", "射手座の頁（f73v）を、Yale の最も細かい写真で小さな升に分け、無作為に 40 個選びました。Stolfi が、ふつうのインクと「なぞり直しの濃いインク」の両方の見本を取った頁です。"),
         ("升は 2 種類の選び方で混ぜてあり、どちらかは伏せてあります。", "なぞり直しのインクは「ふつうより濃く、灰色がかる」と言われています。判定のあとで、画素の値と照らし合わせます。"),
         ('collection("retrace")', 'collection("f73v")'), ("（第 287・289 節）", "（第 295 節）")]
    for a_, b_ in R:
        assert a_ in html, a_; html = html.replace(a_, b_)
    OUT.write_text(html, encoding="utf-8")
    print(f"升 {len(tiles)}・選んだ 40")


if __name__ == "__main__":
    main()
