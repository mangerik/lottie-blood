#!/usr/bin/env python3
"""Writes samples/text.json: text layers with every alignment, a box, outlines and animators.

The letters are stored as shapes, taken from a TrueType font (default: Liberation Sans Bold,
SIL Open Font License). Needs fontTools. Usage: make_text.py [FONT.ttf]
"""
import json, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment

path = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
font = TTFont(path); glyphs, cmap, upem = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
k = lambda v: {"a": 0, "k": v}
def an(*ks):
    return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]}

def char(c):
    pen = DecomposingRecordingPen(glyphs); g = glyphs[cmap[ord(c)]]; g.draw(pen)
    e = lambda p: (p[0] * 100 / upem, -p[1] * 100 / upem)
    paths, at = [], None
    def line(p): paths[-1]["v"].append(p); paths[-1]["i"].append((0, 0)); paths[-1]["o"].append((0, 0))
    def curve(q, p):
        s = paths[-1]; a = s["v"][-1]
        s["o"][-1] = ((q[0] - a[0]) * 2 / 3, (q[1] - a[1]) * 2 / 3)
        s["v"].append(p); s["i"].append(((q[0] - p[0]) * 2 / 3, (q[1] - p[1]) * 2 / 3)); s["o"].append((0, 0))
    for op, args in pen.value:
        if op == "moveTo": paths.append({"v": [], "i": [], "o": [], "c": True}); line(e(args[0]))
        elif op == "lineTo": line(e(args[0]))
        elif op == "qCurveTo":
            for q, p in decomposeQuadraticSegment(args): curve(e(q), e(p))
    r = lambda ps: [[round(x, 3), round(y, 3)] for x, y in ps]
    shapes = [{"ty": "sh", "ks": k({**s, "v": r(s["v"]), "i": r(s["i"]), "o": r(s["o"])})} for s in paths]
    return {"ch": c, "size": 100, "style": "Bold", "w": round(g.width * 100 / upem, 3), "fFamily": "Liberation Sans",
            "data": {"shapes": [{"ty": "gr", "it": shapes}]} if shapes else {}}

red, blue, ink = [.9, .2, .2], [.1, .3, .8], [.1, .1, .15]
def style(text, size=30, **o):
    return {"s": size, "f": "LiberationSans-Bold", "t": text, "ca": 0, "j": 0, "tr": 0, "lh": size * 1.2, "ls": 0, "fc": ink, **o}
def pick(b=1, sh=1, **o):
    return {"t": 0, "xe": k(0), "ne": k(0), "a": k(100), "b": b, "rn": 0, "sh": sh, "s": k(0), "e": k(100), "r": 1, **o}
def text(x, y, s, a=(), g=1, align=(0, 0), later=None):
    keys = [{"s": s, "t": 0}] + ([{"s": later, "t": 30}] if later else [])
    return {"ty": 5, "ip": 0, "op": 60, "st": 0, "sr": 1, "bm": 0, "ks": {"a": k([0, 0]), "p": k([x, y]), "s": k([100, 100]), "r": k(0), "o": k(100)},
            "t": {"d": {"k": keys}, "p": {}, "m": {"g": g, "a": k(list(align))}, "a": [{"nm": "a", "s": s, "a": w} for s, w in a]}}
sweep = dict(s=an((0, 0), (50, 100)))
layers = [
    text(20, 50, style("Lottie Blood", fc=red)), text(300, 100, style("Centered\rtwo lines", j=2, tr=40)), text(580, 50, style("To the right", j=1, fc=blue)),
    text(20, 170, style("Text in a box wraps at the last space that fits", 22, lh=28, sz=[230, 110], ps=[0, -20])),
    text(300, 170, style("Boxed and centered text wraps too", 22, lh=28, j=2, sz=[270, 110], ps=[0, -20], fc=blue)),
    text(20, 310, style("Letters rise", 34), [(pick(**sweep), {"p": k([0, 40]), "o": k(0)})]),
    text(420, 310, style("Spin by word", 34, j=2, fc=red), [(pick(3, 2, **sweep), {"r": k(90), "s": k([20, 20])})], g=2),
    text(20, 390, style("Outline", 48, fc=[1, .85, .2], sc=red, sw=3)), text(420, 390, style("Tracking", 34, j=2), [(pick(), {"t": an((0, 0), (60, 12))})]),
    text(20, 460, style("Smooth wave", 34, fc=blue), [(pick(1, 6, s=an((0, -40), (60, 80)), e=an((0, 0), (60, 120))), {"p": k([0, -20]), "fc": k(red)})]),
    text(420, 460, style("Before", 34, j=2), later=style("After", 34, j=2, fc=red)),
    text(20, 530, style("Eased ramp", 34), [(pick(1, 3, ne=k(60), xe=k(60), o=an((0, -50), (60, 50))), {"s": k([100, 200]), "sk": k(20), "sa": k(0)})]),
    text(420, 530, style("Raised\rlines", 26, j=2, ls=10), [(pick(4, 1, **sweep), {"o": k(20)})], g=3, align=(0, -50)),
]
for i, l in enumerate(layers): l.update(ind=i + 1, nm=l["t"]["d"]["k"][0]["s"]["t"].split("\r")[0])
used = sorted({c for l in layers for q in l["t"]["d"]["k"] for c in q["s"]["t"] if c != "\r"})
fonts = {"list": [{"fName": "LiberationSans-Bold", "fFamily": "Liberation Sans", "fStyle": "Bold", "ascent": 72.9, "origin": 0}]}
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 60, "w": 600, "h": 600, "nm": "text", "ddd": 0, "assets": [], "fonts": fonts, "chars": [char(c) for c in used], "layers": layers},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/text.json"), "w"), separators=(",", ":"))
