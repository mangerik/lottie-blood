#!/usr/bin/env python3
"""Writes samples/modifiers.json: pucker & bloat, zig zag, offset path and twist, one per row.

With `--no-twist` it leaves out the last row, which lottie-web does not draw, to compare the rest.
"""
import json, os, sys

plain = "--no-twist" in sys.argv
k = lambda v: v if isinstance(v, dict) else {"a": 0, "k": v}
def an(*ks): return {"a": 1, "k": [{"t": t, "s": [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]}
def there(a, b): return an((0, a), (45, b), (90, a))
ink, red, blue, gold, green, pale = [.12, .12, .18], [.91, .24, .28], [.18, .42, .9], [.98, .74, .2], [.15, .68, .52], [.95, .95, .98]
def group(*items): return {"ty": "gr", "it": [*items, {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0)}]}
el = lambda w, h: {"ty": "el", "d": 1, "p": k([0, 0]), "s": k([w, h])}
rc = lambda w, h, r=0: {"ty": "rc", "d": 1, "p": k([0, 0]), "s": k([w, h]), "r": k(r)}
star = lambda n, a, b, soft=0: {"ty": "sr", "sy": 1, "d": 1, "pt": k(n), "p": k([0, 0]), "r": k(0), "ir": k(b), "is": k(soft), "or": k(a), "os": k(soft)}
fl = lambda c: {"ty": "fl", "c": k(c + [1]), "o": k(100), "r": 1}
st = lambda c, w=3: {"ty": "st", "c": k(c + [1]), "o": k(100), "w": k(w), "lc": 2, "lj": 2}
def path(v, i=None, o=None, c=False): return {"ty": "sh", "ks": {"a": 0, "k": {"v": v, "i": i or [[0, 0]] * len(v), "o": o or [[0, 0]] * len(v), "c": c}}}
heart = path([[0, 36], [-36, -5], [-18, -31], [0, -16], [18, -31], [36, -5]], [[0, 0], [0, 13], [-11, 0], [-3, -9], [-11, 0], [0, -16]], [[0, 0], [0, -16], [11, 0], [3, -9], [11, 0], [0, 13]], True)
wave = path([[-38, 10], [0, -10], [38, 10]], [[0, 0], [-18, -20], [-10, 20]], [[10, -20], [18, 20], [0, 0]])
line = path([[-36, 16], [-8, -22], [10, 20], [36, -14]])
pucker = lambda a: {"ty": "pb", "a": k(a)}
zigzag = lambda size, ridges, kind: {"ty": "zz", "s": k(size), "r": k(ridges), "pt": k(kind)}
offset = lambda a, join: {"ty": "op", "a": k(a), "lj": join, "ml": k(100)}
twist = lambda a: {"ty": "tw", "a": k(a), "c": k([0, 0])}
look = lambda c: (st(ink), fl(c))

cells = [
    [rc(56, 56), pucker(there(-60, 60)), *look(red)], [el(60, 60), pucker(there(70, -30)), *look(gold)], [star(6, 36, 20), pucker(there(-20, 90)), *look(green)],
    [heart, pucker(there(24, -30)), *look(blue)], [rc(56, 56, 14), pucker(there(110, 30)), *look(red)],
    [el(62, 62), zigzag(there(3, 9), 4, 2), *look(gold)], [rc(60, 60), zigzag(there(-6, 6), 5, 1), *look(green)], [wave, zigzag(there(4, 12), 9, 2), st(blue, 4)],
    [line, zigzag(there(9, 2), 6, 1), st(red, 4)], [heart, zigzag(there(2, 6), 3, 2), *look(gold)],
    [star(5, 32, 14), offset(there(-3, 9), 2), *look(green)], [rc(46, 46), offset(there(-8, 10), 1), *look(blue)], [line, offset(there(2, 9), 2), *look(red)],
    [wave, offset(there(9, 3), 2), *look(gold)], [heart, offset(there(-6, 8), 2), *look(green)],
    [star(5, 42, 18), twist(there(-150, 150)), *look(blue)], [rc(60, 60), twist(there(-200, 200)), *look(red)], [star(9, 42, 26), twist(there(0, 260)), *look(gold)],
    [line, twist(there(-160, 160)), st(green, 4)], [rc(76, 14, 7), twist(there(200, -200)), *look(blue)],
]
layers = []
def add(cell, shapes):
    at = [60 + 120 * (cell % 5), 60 + 120 * (cell // 5)]
    layers.append({"ty": 4, "ind": len(layers) + 1, "ip": 0, "op": 90, "st": 0, "sr": 1, "bm": 0, "shapes": [group(*shapes)], "ks": {"a": k([0, 0]), "p": k(at), "s": k([100, 100]), "r": k(0), "o": k(100)}})
if plain: cells = cells[:15]
for i, shapes in enumerate(cells): add(i, shapes)
for i in range(len(cells)): add(i, [rc(110, 110, 14), fl(pale)])
layers.append({"ty": 1, "ind": len(layers) + 1, "sw": 600, "sh": 480, "sc": "#ffffff", "ip": 0, "op": 90, "st": 0, "sr": 1, "bm": 0, "ks": {"a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100)}})
out = sys.argv[-1] if sys.argv[-1].endswith(".json") else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/modifiers.json")
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 90, "w": 600, "h": 480, "nm": "modifiers", "ddd": 0, "assets": [], "layers": layers}, open(out, "w"), separators=(",", ":"))
