#!/usr/bin/env python3
"""Writes samples/features.json: a grid with one animated cell per renderer feature."""
import json, os
k = lambda v: {"a": 0, "k": v}
def an(*ks, ease=True):  # (time, value) pairs
    o = []
    for t, v in ks:
        v = v if isinstance(v, list) else [v]
        o.append({"t": t, "s": v, "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}})
    return {"a": 1, "k": o}
tr = lambda **e: {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0), **e}
el = lambda s=80, p=(0, 0): {"ty": "el", "d": 1, "p": k(list(p)), "s": k([s, s])}
rc = lambda w=80, h=80, r=0: {"ty": "rc", "d": 1, "p": k([0, 0]), "s": k([w, h]), "r": k(r)}
fl = lambda *c: {"ty": "fl", "c": k(list(c) + [1]), "o": k(100), "r": 1}
st = lambda w=10, cap=2, **e: {"ty": "st", "c": k([.1, .3, .8, 1]), "o": k(100), "w": k(w), "lc": cap, "lj": 2, **e}
gr = lambda *i, **t: {"ty": "gr", "it": list(i) + [tr(**t)]}
star = lambda sy, **e: {"ty": "sr", "sy": sy, "d": 1, "pt": k(5), "p": k([0, 0]), "r": an((0, 0), (60, 90)), "ir": k(20), "is": k(e.get("rs", 0)), "or": k(42), "os": k(e.get("rs", 0))} if sy == 1 else {"ty": "sr", "sy": 2, "d": 1, "pt": k(5), "p": k([0, 0]), "r": an((0, 0), (60, 90)), "or": k(42), "os": k(0)}
grad = lambda t, ty="gf", **e: {"ty": ty, "t": t, "o": k(100), "r": 1, "s": k([-40, 0] if t == 1 else [0, 0]), "e": k([40, 0]), "h": k(0), "a": k(0), "g": {"p": 3, "k": k([0, 1, .2, .1, .5, 1, .9, .1, 1, .1, .3, .9] + e.pop("al", []))}, **e}
tm = lambda m=1: {"ty": "tm", "s": an((0, 0), (60, 40)), "e": an((0, 30), (60, 100)), "o": an((0, 0), (60, 270)), "m": m}
sq = lambda r: {"i": [[0, 0]] * 4, "o": [[0, 0]] * 4, "v": [[-r, -r], [r, -r], [r, r], [-r, r]], "c": True}
mask = lambda mode, r, o=100, inv=False: {"mode": mode, "inv": inv, "pt": k(sq(r)), "o": k(o), "x": k(0)}
rp = lambda n, p, o=None, m=1, **t: {"ty": "rp", "c": k(n), "o": o or k(0), "m": m, "tr": {"ty": "tr", "a": k([0, 0]), "p": k(p), "s": k([100, 100]), "r": k(0), "so": k(100), "eo": k(100), **t}}
red, blue = fl(.9, .2, .2), fl(.1, .3, .8)
cells = [
  dict(shapes=[gr(el(), grad(1))]), dict(shapes=[gr(rc(80, 80, 16), grad(2))]),
  dict(shapes=[gr(rc(), grad(1, al=[0, 1, 1, 0]))]), dict(shapes=[gr(el(70), grad(1, "gs", w=k(12), lc=1, lj=1, ml=4))]),
  dict(shapes=[gr(el(), tm(), st())]), dict(shapes=[gr(rc(), el(50), tm(2), st(6))]),
  dict(shapes=[gr(rc(), st(6, 1, d=[{"n": "d", "nm": "dash", "v": k(14)}, {"n": "g", "nm": "gap", "v": k(9)}, {"n": "o", "nm": "offset", "v": an((0, 0), (60, 46))}]))]),
  dict(shapes=[gr(star(1), red)]), dict(shapes=[gr(star(2), blue)]), dict(shapes=[gr(star(1, rs=60), red)]),
  dict(shapes=[gr(rc(60, 60), red, sk=an((0, 0), (60, 30)), sa=k(20), r=k(10))]),
  dict(shapes=[gr(el(60, (-15, 0)), el(60, (15, 0)), red, o=k(50)), gr(rc(90, 30), blue)]),
  dict(shapes=[gr(el(), red)], masksProperties=[mask("a", 30)]), dict(shapes=[gr(el(), red)], masksProperties=[mask("s", 20)]),
  dict(shapes=[gr(el(), red)], masksProperties=[mask("a", 38), mask("s", 15, 60)]), dict(shapes=[gr(el(), red)], masksProperties=[mask("a", 20, inv=True)]),
  dict(shapes=[gr(rc(), blue)], tt=1), dict(shapes=[gr(rc(), blue)], tt=2), dict(shapes=[gr(rc(), blue)], tt=3),
  dict(shapes=[gr(rc(40, 40), red)], move=True),
  dict(shapes=[gr(gr(el(20, (-30, 0)), red), rp(4, [18, 0]))]), dict(shapes=[gr(gr(rc(14, 14), blue, p=k([0, -32])), rp(8, [0, 0], r=k(45), so=k(100), eo=k(20)))]),
  dict(shapes=[gr(rc(50, 50), red, rp(4, [6, 6], o=an((0, -1), (60, 1)), s=k([80, 80]), eo=k(40), m=2))]),
  dict(shapes=[gr(star(1), {"ty": "rd", "r": an((0, 0), (60, 14))}, red)]),
  dict(shapes=[gr(rc(16, 60), rp(3, [26, 0], o=k(-1)), tm(), {"ty": "rd", "r": k(6)}, st(5))]),
]
layers, n = [], 0
for i, c in enumerate(cells):
    x, y = 60 + 120 * (i % 5), 60 + 120 * (i // 5)
    pos = k([x, y])
    if c.pop("move", 0):
        pos = {"a": 1, "k": [{"t": 0, "s": [x - 30, y + 30], "to": [0, -60], "ti": [0, -60], "o": {"x": .4, "y": 0}, "i": {"x": .6, "y": 1}}, {"t": 60, "s": [x + 30, y + 30]}]}
    ks = {"a": k([0, 0]), "p": pos, "s": k([100, 100]), "r": k(0), "o": k(100)}
    base = {"ty": 4, "ip": 0, "op": 60, "st": 0, "sr": 1, "bm": 0, "ks": ks}
    if "tt" in c:
        n += 1; layers.append({**base, "ind": n, "td": 1, "shapes": [gr(el(60), fl(.9, .8, .2), p=an((0, [-15, 0]), (60, [15, 0])))]})
    n += 1
    if "masksProperties" in c: c["hasMask"] = True
    layers.append({**base, "ind": n, **c})
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 60, "w": 600, "h": 600, "nm": "features", "ddd": 0, "assets": [], "layers": layers},
          open(os.path.join(os.path.dirname(__file__), "../samples/features.json"), "w"))
