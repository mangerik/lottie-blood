#!/usr/bin/env python3
"""Writes samples/letters.json: letters that turn in space, blur, change hue and follow an expression.

The letters are stored as shapes, taken from a TrueType font (default: Liberation Sans Bold,
SIL Open Font License). Needs fontTools. Usage: make_letters.py [FONT.ttf]
"""
import json, os, sys
from glyphs import chars

path = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
k = lambda v: {"a": 0, "k": v}
def an(*ks):
    return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.3], "y": [0]}, "i": {"x": [.5], "y": [1]}} for t, v in ks]}
red, blue, ink, green = [.91, .24, .28], [.18, .42, .9], [.12, .12, .18], [.15, .68, .52]
END = 120
def style(text, size, color, **o): return {"s": size, "f": "LiberationSans-Bold", "t": text, "ca": 0, "j": 2, "tr": 0, "lh": size * 1.2, "ls": 0, "fc": color, **o}
def pick(b=1, sh=1, **o): return {"t": 0, "xe": k(0), "ne": k(0), "a": k(100), "b": b, "rn": 0, "sh": sh, "s": k(0), "e": k(100), "r": 1, **o}
def script(x): return {**pick(), "t": 1, "a": {"a": 0, "k": 100, "x": "var $bm_rt;\n$bm_rt = " + x + ";"}}
# Letters come in one by one, stay, and leave the same way.
coming = pick(1, 2, s=k(0), e=k(100), o=an((0, -100), (50, 100), (75, 100), (END, -100)))
def text(y, s, animators, ddd=0, align=(0, 0), turn=0):
    ks = {"a": k([0, 0, 0]), "p": k([300, y, 0]), "s": k([100, 100, 100]), "o": k(100)}
    ks.update({"rx": k(0), "ry": turn if isinstance(turn, dict) else k(turn), "rz": k(0), "or": k([0, 0, 0])} if ddd else {"r": k(0)})
    return {"ty": 5, "ip": 0, "op": END, "st": 0, "sr": 1, "bm": 0, "ddd": ddd, "ks": ks, "nm": s["t"],
            "t": {"d": {"k": [{"s": s, "t": 0}]}, "p": {}, "m": {"g": 1, "a": k(list(align))}, "a": [{"nm": "a", "s": q, "a": w} for q, w in animators]}}
layers = [
    {"ty": 13, "ddd": 1, "ip": 0, "op": END, "st": 0, "sr": 1, "nm": "camera", "pe": k(520), "ks": {"o": k(100), "p": k([300, 190, -520]), "a": k([300, 210, 0]), "rx": k(0), "ry": k(0), "rz": k(0), "or": k([0, 0, 0])}},
    text(95, style("PERSPECTIVE", 72, ink), [(coming, {"ry": k(100), "p": k([0, 0, 160]), "o": k(0)})], 1, (0, -36), an((0, -18), (60, 18), (END, -18))),
    text(195, style("Out of the blur", 60, blue), [(coming, {"bl": k([36, 36]), "o": k(0)})]),
    text(295, style("Around the wheel", 58, red), [(pick(1, 2), {"fh": an((0, 0), (END, 720))})]),
    text(395, style("Expression", 72, green), [(script("Math.sin(textIndex * .7 + time * Math.PI) * 100"), {"p": k([0, 22]), "r": k(8)})], 0, (0, -36)),
    {"ty": 1, "ddd": 0, "ip": 0, "op": END, "st": 0, "sr": 1, "bm": 0, "nm": "back", "sw": 600, "sh": 450, "sc": "#f4f3fa", "ks": {"a": k([0, 0, 0]), "p": k([0, 0, 0]), "s": k([100, 100, 100]), "r": k(0), "o": k(100)}},
]
for i, l in enumerate(layers): l["ind"] = i + 1
used = sorted({c for l in layers if l["ty"] == 5 for q in l["t"]["d"]["k"] for c in q["s"]["t"]})
fonts = {"list": [{"fName": "LiberationSans-Bold", "fFamily": "Liberation Sans", "fStyle": "Bold", "ascent": 72.9, "origin": 0}]}
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": END, "w": 600, "h": 450, "nm": "letters", "ddd": 1, "assets": [], "fonts": fonts, "chars": chars(path, "Liberation Sans", "Bold", used), "layers": layers},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/letters.json"), "w"), separators=(",", ":"))
