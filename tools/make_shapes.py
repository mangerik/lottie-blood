#!/usr/bin/env python3
"""Writes samples/shapes.json: merge paths, auto-orient, mask expansion and mask feather, one per cell.

With `--no-merge` it leaves out the merge paths, which lottie-web does not draw, to compare the rest.
"""
import json, os, sys

plain = "--no-merge" in sys.argv
k = lambda v: {"a": 0, "k": v}
def an(*ks): return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]}
ink, red, blue, gold, green, pale = [.12, .12, .18], [.91, .24, .28], [.18, .42, .9], [.98, .74, .2], [.15, .68, .52], [.95, .95, .98]
def group(*items, p=None, r=None): return {"ty": "gr", "it": [*items, {"ty": "tr", "a": k([0, 0]), "p": p or k([0, 0]), "s": k([100, 100]), "r": r or k(0), "o": k(100), "sk": k(0), "sa": k(0)}]}
el = lambda s, p=[0, 0]: {"ty": "el", "d": 1, "p": p if isinstance(p, dict) else k(p), "s": s if isinstance(s, dict) else k([s, s])}
rc = lambda w, h, x=0, y=0, r=0: {"ty": "rc", "d": 1, "p": k([x, y]), "s": k([w, h]), "r": k(r)}
star = lambda n, a, b, r: {"ty": "sr", "sy": 1, "d": 1, "pt": k(n), "p": k([0, 0]), "r": r, "ir": k(b), "is": k(0), "or": k(a), "os": k(0)}
fl = lambda c: {"ty": "fl", "c": k(c + [1]), "o": k(100), "r": 1}
st = lambda c, w: {"ty": "st", "c": k(c + [1]), "o": k(100), "w": k(w), "lc": 2, "lj": 2}
def path(v, i=None, o=None): return {"ty": "sh", "ks": k({"v": v, "i": i or [[0, 0]] * len(v), "o": o or [[0, 0]] * len(v), "c": True})}
heart = path([[0, 40], [-40, -6], [-20, -34], [0, -18], [20, -34], [40, -6]], [[0, 0], [0, 14], [-12, 0], [-4, -10], [-12, 0], [0, -18]], [[0, 0], [0, -18], [12, 0], [4, -10], [12, 0], [0, 14]])
mm = lambda mode: {"ty": "mm", "mm": mode}

layers = []
def add(cell, shapes, dx=0, dy=0, **o):
    x, y = 60 + 120 * (cell % 5), 60 + 120 * (cell // 5)
    ks = {"a": k([0, 0]), "p": k([x + dx, y + dy]), "s": k([100, 100]), "r": k(0), "o": k(100)}
    ks.update({q: o.pop(q) for q in list(ks) if q in o})
    layers.append({"ty": 4, "ind": len(layers) + 1, "ip": 0, "op": 60, "st": 0, "sr": 1, "bm": 0, "ks": ks, "shapes": shapes, **o})
    return layers[-1]
def road(cell, points):
    """Keyframes along a path of points with their tangents."""
    x, y = 60 + 120 * (cell % 5), 60 + 120 * (cell // 5)
    out = []
    for n, (t, p, to, ti) in enumerate(points):
        q = {"t": t, "s": [x + p[0], y + p[1], 0]}
        if n + 1 < len(points): q.update(to=[*to, 0], ti=[*ti, 0], o={"x": .4, "y": .1}, i={"x": .6, "y": .9})
        out.append(q)
    return {"a": 1, "k": out}

if not plain:
    slide = an((0, [28, 0]), (30, [4, 0]), (60, [28, 0]))
    for mode, color in zip((1, 2, 3, 4, 5), (red, gold, green, blue, red)):
        add(mode - 1, [group(el(56, [-14, 0]), el(56, slide), mm(mode), st(ink, 3), fl(color))])
    dots = [el(15, [-36 + 18 * (i % 5) + 9 * (i // 5 % 2), -36 + 18 * (i // 5)]) for i in range(25)]
    add(5, [group(heart, group(*dots, p=an((0, [-9, 0]), (60, [9, 0]))), mm(4), fl([1, .8, .82])), group(heart, fl(red))])
    add(6, [group(rc(76, 76, r=16), star(5, 32, 14, an((0, 0), (60, 144))), mm(3), fl(blue))])
    add(7, [group(el(84), rc(16, 100, -22), rc(16, 100, 0), rc(16, 100, 22), mm(3), st(ink, 3), fl(gold))])
    add(8, [group(star(8, 44, 26, an((0, 0), (60, 90))), star(8, 44, 26, an((0, 45), (60, -45))), mm(5), fl(green))])
    add(9, [group(rc(70, 26, r=13), group(rc(70, 26, r=13), r=an((0, 0), (60, 180))), mm(2), {"ty": "tm", "s": k(0), "e": an((0, 20), (60, 100)), "o": k(0), "m": 1}, st(red, 5))])
arrow = [group(path([[18, 0], [-14, 14], [-6, 0], [-14, -14]]), fl(red))]
loop = [(0, (-34, 20), (0, -40), (-24, 0)), (30, (12, -30), (24, 0), (0, -24)), (60, (30, 28), None, None)]
add(10, arrow, p=road(10, loop), ao=1)
x, y = 60 + 120 * 1, 60 + 120 * 2
add(11, arrow, p={"s": True, "x": an((0, x - 36), (40, x + 36)), "y": an((0, y + 30), (20, y - 20), (40, y + 30))}, ao=1)
lead = add(12, [group(rc(34, 18, r=5), fl(blue))], p=road(12, loop), ao=1)
add(12, [group(el(12), fl(gold))], p=k([-24, 0]), parent=lead["ind"])
for cell, spread in ((13, an((0, 0), (60, 14))), (14, an((0, 0), (60, -10)))):
    corners = path([[-22, -22], [22, -22], [22, 22], [-22, 22]])["ks"]
    add(cell, [group(rc(100, 100), fl(green if cell == 13 else gold))], hasMask=True, masksProperties=[{"inv": False, "mode": "a", "pt": corners, "o": k(100), "x": spread, **({} if plain or cell == 13 else {"f": an((0, [0, 0]), (60, [16, 16]))})}])
for i in range(10 if plain else 0, 15): add(i, [group(rc(110, 110, r=14), fl(pale))])
layers.append({"ty": 1, "ind": len(layers) + 1, "sw": 600, "sh": 360, "sc": "#ffffff", "ip": 0, "op": 60, "st": 0, "sr": 1, "bm": 0, "ks": {"a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100)}})
out = sys.argv[-1] if sys.argv[-1].endswith(".json") else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/shapes.json")
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 60, "w": 600, "h": 360, "nm": "shapes", "ddd": 0, "assets": [], "layers": layers}, open(out, "w"), separators=(",", ":"))
