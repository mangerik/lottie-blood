#!/usr/bin/env python3
"""Writes samples/effects.json: a grid with the 15 blend modes and then the layer effects."""
import json, os

k = lambda v: {"a": 0, "k": v}
def an(*ks): return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]}
tr = {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0)}
group = lambda *i: {"ty": "gr", "it": [*i, tr]}
el = lambda s, x=0, y=0: {"ty": "el", "d": 1, "p": k([x, y]), "s": k([s, s])}
rc = lambda w, h, x=0, y=0, r=0: {"ty": "rc", "d": 1, "p": k([x, y]), "s": k([w, h]), "r": k(r)}
fl = lambda c, o=100: {"ty": "fl", "c": k(c + [1]), "o": k(o), "r": 1}
def grad(*stops, y=False):
    return {"ty": "gf", "t": 1, "o": k(100), "r": 1, "s": k([0, -40] if y else [-40, 0]), "e": k([0, 40] if y else [40, 0]), "g": {"p": len(stops), "k": k([v for s in stops for v in s])}}
sunset = grad((0, .15, .1, .4), (.5, .9, .3, .25), (1, 1, .9, .5))
cool = grad((0, .95, .95, 1), (.5, .2, .6, .8), (1, .1, .15, .2), y=True)
def fx(ty, *values): return {"ty": ty, "nm": str(ty), "en": 1, "ef": [{"ty": 0, "v": v if isinstance(v, dict) else k(v)} for v in values], "fs": {"x": "-100%", "y": "-100%", "width": "300%", "height": "300%"}}
art = [group(el(26, -14, -14), fl([1, 1, 1])), group(rc(70, 70, r=10), sunset)]
effects = [
    [fx(29, an((0, 0), (60, 40)), 1, 0)], [fx(29, 40, 2, 0)], [fx(29, 5, 1, 0)],
    [fx(25, [0, 0, 0, 1], 160, an((0, 0), (60, 360)), 12, 16)], [fx(25, [.1, .3, .9, 1], 255, 135, 10, 0)],
    [fx(20, [.1, 0, .3, 1], [1, .95, .8, 1], 100)], [fx(21, 0, 0, [.1, .6, .5, 1], 0, 0, 0, an((0, 1), (60, .3)))],
    [fx(23, [1, .95, .7, 1], [.9, .3, .4, 1], [.1, .05, .3, 1])], [fx(21, 0, 0, [.9, .2, .2, 1], 0, 0, 0, 1), fx(29, 20, 1, 0)],
    [fx(29, 12, 3, 0)],
]
layers = []
def add(cell, shapes, **o):
    x, y = 60 + 120 * (cell % 5), 60 + 120 * (cell // 5)
    layers.append({"ty": 4, "ip": 0, "op": 60, "st": 0, "sr": 1, "bm": 0, "ks": {"a": k([0, 0]), "p": o.pop("p", None) or k([x, y]), "s": k([100, 100]), "r": k(o.pop("r", 0)), "o": k(o.pop("o", 100))}, "shapes": shapes, **o})
for mode in range(1, 16):
    add(mode - 1, [group(el(76, 12, 12), cool)], bm=mode, o=100 if mode % 2 else 80)
    add(mode - 1, [group(rc(80, 80, -6, -6), sunset)])
for i, e in enumerate(effects): add(15 + i, art, ef=e, r=20 if i == 4 else 0)
for i, l in enumerate(layers): l["ind"] = i + 1
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 60, "w": 600, "h": 600, "nm": "effects", "ddd": 0, "assets": [], "layers": layers},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/effects.json"), "w"))
