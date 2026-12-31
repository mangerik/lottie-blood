#!/usr/bin/env python3
"""Writes samples/crossing.json: 3D layers that cut through each other, or overlap in a ring, one scene per cell."""
import json, math, os, sys

k = lambda v: v if isinstance(v, dict) else {"a": 0, "k": v}
def an(*ks): return {"a": 1, "k": [{"t": t, "s": [v], "o": {"x": [.4], "y": [.1]}, "i": {"x": [.6], "y": [.9]}} for t, v in ks]}
def even(a, b): return {"a": 1, "k": [{"t": t, "s": [v], "o": {"x": [.3], "y": [.3]}, "i": {"x": [.7], "y": [.7]}} for t, v in ((0, a), (90, b))]}
red, blue, green, gold = "#e83d47", "#2e6be6", "#26ad85", "#fabd33"
W, H = 300, 240

def layer(ty, p, a=(0, 0, 0), rx=0, ry=0, rz=0, turn=0, o=100, **more):
    return {"ty": ty, "ip": 0, "op": 90, "st": 0, "sr": 1, "bm": 0, "ddd": 1, **more,
            "ks": {"o": k(o), "p": k(list(p)), "a": k(list(a)), "s": k([100, 100, 100]), "rx": k(rx), "ry": k(ry), "rz": k(rz), "or": k([0, 0, turn])}}
def solid(color, w, h, p=(W / 2, H / 2, 0), **o): return layer(1, p, (w / 2, h / 2, 0), sw=w, sh=h, sc=color, **o)
def shape(items, **o): return layer(4, (W / 2, H / 2, 0), shapes=[{"ty": "gr", "it": [*items, {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0)}]}], **o)
el = lambda s: {"ty": "el", "d": 1, "p": k([0, 0]), "s": k([s, s])}
fl = lambda c: {"ty": "fl", "c": k(c + [1]), "o": k(100), "r": 1}
st = lambda c, w: {"ty": "st", "c": k(c + [1]), "o": k(100), "w": k(w), "lc": 2, "lj": 2}
eye = layer(13, (W / 2, 70, -420), (W / 2, H / 2, 0), pe=k(430))

ring = []
for i, color in enumerate((red, blue, green)):
    t = math.radians(i * 120)
    ring.append(solid(color, 170, 32, (W / 2 - 31 * math.sin(t), H / 2 + 31 * math.cos(t), 0), ry=an((0, 12), (45, 18), (90, 12)), turn=i * 120))
scenes = [
    [solid(red, 150, 120, ry=even(40, 400), o=80), solid(blue, 150, 120, ry=-35, rx=20, o=80)],
    [solid(red, 140, 110, ry=even(0, 180)), solid(gold, 140, 110, ry=even(90, 270)), solid(green, 150, 150, rx=80, rz=even(0, 90))],
    ring,
    [shape([el(180), st([.98, .74, .2], 16)], rx=an((0, 70), (45, 100), (90, 70)), ry=18), shape([el(96), fl([.18, .42, .9])]), shape([el(140), st([.95, .55, .3], 5)], rx=an((0, 70), (45, 100), (90, 70)), ry=18)],
]
assets, layers = [], []
flat = lambda ty, p, **o: {"ty": ty, "ind": len(layers) + 1, "ip": 0, "op": 90, "st": 0, "sr": 1, "bm": 0, "ddd": 0, **o, "ks": {"a": k([0, 0, 0]), "p": k([*p, 0]), "s": k([100, 100, 100]), "r": k(0), "o": k(100)}}
for i, scene in enumerate(scenes):
    assets.append({"id": f"s{i}", "layers": [{**l, "ind": n + 1} for n, l in enumerate([eye, *scene])]})
    layers.append(flat(0, (W * (i % 2), H * (i // 2)), refId=f"s{i}", w=W, h=H))
layers.append(flat(1, (0, 0), sw=2 * W, sh=2 * H, sc="#f4f3fa"))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/crossing.json")
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 90, "w": 2 * W, "h": 2 * H, "nm": "crossing", "ddd": 1, "assets": assets, "layers": layers}, open(out, "w"), separators=(",", ":"))
