#!/usr/bin/env python3
"""Writes samples/textpath.json: text along paths, with every option.

The letters are stored as shapes, taken from a TrueType font (default: Liberation Sans Bold,
SIL Open Font License). Needs fontTools. Usage: make_textpath.py [FONT.ttf]
"""
import json, os, sys
from glyphs import chars

path = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
k = lambda v: {"a": 0, "k": v}
def an(*ks):
    return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]}
red, blue, ink, pale = [.9, .2, .2], [.1, .3, .8], [.1, .1, .15], [.8, .82, .88]

def curve(v, i, o, c=False): return {"i": i, "o": o, "v": v, "c": c}
wave = curve([[0, 40], [130, 40], [260, 40]], [[0, 0], [-50, 50], [-50, 50]], [[50, -50], [50, -50], [0, 0]])
flat = curve([[0, 20], [130, 60], [260, 20]], [[0, 0], [-60, 0], [-60, 20]], [[60, 20], [60, 0], [0, 0]])
bent = curve([[0, 60], [110, 0], [260, 60]], [[0, 0], [0, 0], [0, 0]], [[0, 0], [0, 0], [0, 0]])
r, h = 62, 62 * .5519
ring = curve([[130, 0], [130 + r, r], [130, 2 * r], [130 - r, r]], [[-h, 0], [0, -h], [h, 0], [0, h]], [[h, 0], [0, h], [-h, 0], [0, -h]], True)

def style(text, size=22, **o): return {"s": size, "f": "LiberationSans-Bold", "t": text, "ca": 0, "j": 0, "tr": 0, "lh": size * 1.2, "ls": 0, "fc": ink, **o}
def pick(b=1, sh=1, **o): return {"t": 0, "xe": k(0), "ne": k(0), "a": k(100), "b": b, "rn": 0, "sh": sh, "s": k(0), "e": k(100), "r": 1, **o}
layers = []
def text(cell, way, s, a=(), g=1, align=(0, 0), first=k(0), reverse=0, across=1, force=0):
    ks = {"a": k([0, 0]), "p": k([20 + 300 * (cell % 2), 25 + 145 * (cell // 2)]), "s": k([100, 100]), "r": k(0), "o": k(100)}
    shape = way if "a" in way else k(way)
    top = {"ip": 0, "op": 60, "st": 0, "sr": 1, "bm": 0, "ks": ks}
    layers.append({"ty": 5, **top, "nm": s["t"].split("\r")[0], "hasMask": True,
                   "masksProperties": [{"inv": False, "mode": "n", "pt": shape, "o": k(100), "x": k(0), "nm": "Path"}],
                   "t": {"d": {"k": [{"s": s, "t": 0}]}, "m": {"g": g, "a": k(list(align))}, "a": [{"nm": "a", "s": q, "a": w} for q, w in a],
                         "p": {"m": 0, "f": first, "l": k(0), "r": k(reverse), "p": k(across), "a": k(force)}}})
    layers.append({"ty": 4, **top, "nm": "Line", "shapes": [{"ty": "gr", "it": [{"ty": "sh", "ks": shape}, {"ty": "st", "c": k(pale + [1]), "o": k(100), "w": k(1.5), "lc": 1, "lj": 1},
                  {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100)}]}]})
bob = {"a": 1, "k": [{"t": 0, "s": [wave], "o": {"x": .4, "y": 0}, "i": {"x": .6, "y": 1}}, {"t": 60, "s": [flat]}]}
text(0, bob, style("Text on a moving path", fc=red))
text(1, ring, style("Round and round it goes, ", 21, tr=30, fc=blue), first=an((0, 0), (60, 200)))
text(2, wave, style("Centered", j=2), first=an((0, -40), (60, 40)))
text(3, wave, style("To the right", j=1, fc=red))
text(4, flat, style("Upright letters", fc=blue), across=0)
text(5, flat, style("Spread out"), force=1)
text(6, ring, style("The other way", fc=red), reverse=1, first=k(20))
text(7, bent, style("Letters drop in", 24, j=2), [(pick(s=an((0, 0), (50, 100))), {"p": k([0, -40]), "o": k(0), "r": k(90)})])
json_out = {"v": "5.7.0", "fr": 30, "ip": 0, "op": 60, "w": 600, "h": 600, "nm": "text on paths", "ddd": 0, "assets": [],
            "fonts": {"list": [{"fName": "LiberationSans-Bold", "fFamily": "Liberation Sans", "fStyle": "Bold", "ascent": 72.9, "origin": 0}]}, "layers": layers}
for i, l in enumerate(layers): l.update(ind=i + 1)
used = sorted({c for l in layers if l["ty"] == 5 for c in l["t"]["d"]["k"][0]["s"]["t"] if c != "\r"})
json_out["chars"] = chars(path, "Liberation Sans", "Bold", used)
json.dump(json_out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/textpath.json"), "w"), separators=(",", ":"))
