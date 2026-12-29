#!/usr/bin/env python3
"""Writes samples/promo.json, a product promo template, and samples/promo/ with data to fill it.

Replaceable layers: Product, Tagline, Price, Photo, Accent, Paper. Needs Pillow, fontTools and
Liberation Sans. Basic Latin letters are stored in the file, so it renders the same everywhere.
"""
import csv, json, os
from glyphs import chars
from PIL import Image, ImageDraw

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples")
k = lambda v: {"a": 0, "k": v}
def an(*ks, o=(.2, 0), i=(.1, 1)):
    return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [o[0]], "y": [o[1]]}, "i": {"x": [i[0]], "y": [i[1]]}} for t, v in ks]}
def ks(p, a=(0, 0), s=None, r=None, o=None): return {"a": k(list(a)), "p": p if isinstance(p, dict) else k(list(p)), "s": s or k([100, 100]), "r": r or k(0), "o": o or k(100)}
def layer(name, ty, place, start=0, **o): return {"nm": name, "ty": ty, "ip": start, "op": 120, "st": 0, "sr": 1, "bm": 0, "ks": place, **o}
def text(name, s, t, start=0, anim=()):
    return layer(name, 5, t, start, t={"d": {"k": [{"t": 0, "s": s}]}, "p": {}, "m": {"g": 1, "a": k([0, 0])}, "a": [{"nm": "in", "s": q, "a": w} for q, w in anim]})
def style(t, size, color, font="LiberationSans-Bold", **o): return {"s": size, "f": font, "t": t, "j": 0, "tr": 0, "lh": size * 1.15, "ls": 0, "fc": color, **o}
def reveal(start, end, **o): return {"t": 0, "xe": k(0), "ne": k(0), "a": k(100), "b": 1, "rn": 0, "sh": 2, "s": k(0), "e": k(100), "o": an((start, -40), (end, 100), o=(.3, .3), i=(.7, .7)), "r": 1, **o}
fill = lambda c: {"ty": "fl", "c": k(c + [1]), "o": k(100), "r": 1}
tr = {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0)}
group = lambda *i: {"ty": "gr", "it": [*i, tr]}

def picture(kind, back, front, light):
    n = 1440; im = Image.new("RGB", (n, n), back); d = ImageDraw.Draw(im); c = n // 2
    shade = tuple(int(v * .82) for v in back); dark = tuple(int(v * .78) for v in front)
    d.ellipse([n * .2, n * .74, n * .8, n * .86], fill=shade)
    if kind == "cup":
        d.ellipse([n * .62, n * .4, n * .84, n * .64], outline=dark, width=48)
        d.polygon([(n * .27, n * .32), (n * .73, n * .32), (n * .66, n * .8), (n * .34, n * .8)], fill=front)
        d.polygon([(n * .58, n * .32), (n * .73, n * .32), (n * .66, n * .8), (n * .56, n * .8)], fill=dark); d.ellipse([n * .27, n * .27, n * .73, n * .37], fill=light)
    elif kind == "lamp":
        d.rectangle([c - 16, n * .5, c + 16, n * .78], fill=dark); d.ellipse([n * .34, n * .75, n * .66, n * .82], fill=dark)
        d.polygon([(n * .4, n * .2), (n * .6, n * .2), (n * .74, n * .54), (n * .26, n * .54)], fill=front); d.polygon([(n * .54, n * .2), (n * .6, n * .2), (n * .74, n * .54), (n * .58, n * .54)], fill=dark)
        d.ellipse([n * .26, n * .5, n * .74, n * .58], fill=light)
    else:
        d.rounded_rectangle([n * .28, n * .34, n * .72, n * .8], 90, fill=front); d.rounded_rectangle([n * .58, n * .34, n * .72, n * .8], 90, fill=dark)
        d.arc([n * .4, n * .2, n * .6, n * .46], 180, 360, fill=dark, width=36); d.rounded_rectangle([n * .35, n * .55, n * .65, n * .73], 40, fill=light)
    return im.resize((720, 720), Image.LANCZOS)

os.makedirs(here + "/promo", exist_ok=True)
rows = [
    ("Kopi Gayo", "Dipanggang pagi ini, sampai besok", "Rp 85.000", "cup", "#c8401f", ((244, 201, 160), (200, 64, 31), (70, 32, 20))),
    ("Lampu Senja", "Cahaya hangat untuk meja kerja", "Rp 249.000", "lamp", "#0d5c63", ((190, 222, 216), (13, 92, 99), (255, 226, 150))),
    ("Tas Jelajah", "Muat laptop 16 inci dan baju dua hari", "Rp 412.000", "bag", "#5b3fa0", ((214, 204, 240), (91, 63, 160), (247, 196, 92))),
]
with open(here + "/promo/products.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["Product", "Tagline", "Price", "Photo", "Accent"])
    for name, tag, price, kind, accent, colors in rows:
        picture(kind, *colors).save(f"{here}/promo/{kind}.jpg", quality=86); w.writerow([name, tag, price, kind + ".jpg", accent])

ink, paper = [.1, .08, .1], [1, .98, .95]
ease = dict(o=(.7, 0), i=(.2, 1))
layers = [
    text("Price", style("Rp 0", 64, [1, 1, 1], j=2), ks([300, 1148], o=an((50, 0), (60, 100))), 0),
    layer("Accent", 4, ks([80, 1125], a=[0, 0], s=an((42, [0, 100]), (62, [100, 100]), **ease)), shapes=[group({"ty": "rc", "d": 1, "p": k([220, 0]), "s": k([440, 116]), "r": k(58)}, fill([.8, .25, .12]))]),
    text("Tagline", style("Tagline", 36, ink, "LiberationSans", sz=[560, 130], ps=[0, -36], lh=46), ks([80, 966]), 0, [(reveal(34, 70), {"o": k(0), "p": k([0, 18])})]),
    text("Product", style("Product name", 84, ink), ks([80, 890]), 0, [(reveal(18, 48), {"o": k(0), "p": k([0, 60])})]),
    layer("Photo", 2, ks([360, 366], a=[360, 360], s=an((0, [128, 128]), (120, [104, 104]), o=(.1, .4), i=(.6, 1))), refId="photo", hasMask=True,
          masksProperties=[{"mode": "a", "inv": False, "o": k(100), "x": k(0), "pt": an(*[(t, [{"c": True, "v": [[0, 0], [720, 0], [720, b], [0, c]], "i": [[0, 0]] * 4, "o": [[0, 0]] * 4}]) for t, b, c in ((0, 0, 0), (26, 640, 720))], **ease)}]),
    layer("Accent", 1, ks([0, 0]), sw=720, sh=1280, sc="#cc4020", op_=0),
    layer("Paper", 1, ks([0, 0]), sw=720, sh=1280, sc="#fffaf2"),
]
layers[5]["ks"]["p"] = an((0, [0, 0]), (30, [0, -1290]), **ease); layers[5].pop("op_")
for i, l in enumerate(layers): l["ind"] = i + 1
fonts = {"list": [{"fName": n, "fFamily": "Liberation Sans", "fStyle": s, "ascent": 72.9} for n, s in (("LiberationSans-Bold", "Bold"), ("LiberationSans", "Regular"))]}
folder = "/usr/share/fonts/truetype/liberation/LiberationSans-"
letters = [c for s in ("Bold", "Regular") for c in chars(folder + s + ".ttf", "Liberation Sans", s, map(chr, range(32, 127)))]
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 120, "w": 720, "h": 1280, "nm": "promo", "ddd": 0, "fonts": fonts, "chars": letters,
           "assets": [{"id": "photo", "w": 720, "h": 720, "u": "promo/", "p": "cup.jpg", "e": 0}], "layers": layers}, open(here + "/promo.json", "w"), separators=(",", ":"))
