#!/usr/bin/env python3
"""Writes samples/paint.json: radial gradients with a highlight, and every way to combine masks.

With `--no-masks` it leaves out the masks, some of which lottie-web draws as plain adding, to compare the rest.
"""
import json, os, sys

plain = "--no-masks" in sys.argv
k = lambda v: v if isinstance(v, dict) and "k" in v else {"a": 0, "k": v}
def an(*ks): return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]}
def even(a, b): return {"a": 1, "k": [{"t": t, "s": [v], "o": {"x": [.3], "y": [.3]}, "i": {"x": [.7], "y": [.7]}} for t, v in ((0, a), (90, b))]}
def there(a, b): return an((0, a), (45, b), (90, a))
def group(*items): return {"ty": "gr", "it": [*items, {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0)}]}
el = lambda s: {"ty": "el", "d": 1, "p": k([0, 0]), "s": k([s, s])}
rc = lambda w, h, r=0: {"ty": "rc", "d": 1, "p": k([0, 0]), "s": k([w, h]), "r": k(r)}
fl = lambda c: {"ty": "fl", "c": k(c + [1]), "o": k(100), "r": 1}
def ball(colors, h, a, reach=46, ty="gf", **more):
    stops = [x for i, c in enumerate(colors) for x in (i / (len(colors) - 1), *c)]
    return {"ty": ty, "t": 2, "o": k(100), "r": 1, "s": k([0, 0]), "e": k([reach, 0]), "h": k(h), "a": k(a), "g": {"p": len(colors), "k": k(stops)}, **more}
white, pale = [1, 1, 1], [.95, .95, .98]
red, blue, gold, green = [.91, .24, .28], [.18, .42, .9], [.98, .74, .2], [.15, .68, .52]
dark = lambda c: [v * .35 for v in c]
def oval(x, y, r):
    c = r * .5523
    return {"i": [[-c, 0], [0, -c], [c, 0], [0, c]], "o": [[c, 0], [0, c], [-c, 0], [0, -c]], "v": [[x, y - r], [x + r, y], [x, y + r], [x - r, y]], "c": True}
def moving(r, dx):
    return {"a": 1, "k": [{"t": t, "s": [oval(x, 0, r)], "o": {"x": .4, "y": 0}, "i": {"x": .6, "y": 1}} for t, x in ((0, dx), (45, dx / 4), (90, dx))]}

layers = []
def add(cell, shapes, **o):
    at = [60 + 120 * (cell % 5), 60 + 120 * (cell // 5)]
    layers.append({"ty": 4, "ind": len(layers) + 1, "ip": 0, "op": 90, "st": 0, "sr": 1, "bm": 0, "shapes": shapes, "ks": {"a": k([0, 0]), "p": k(at), "s": k([100, 100]), "r": k(0), "o": k(100)}, **o})
def mask(mode, path, o=100, f=0, inv=False): return {"inv": inv, "mode": mode, "pt": k(path), "o": k(o), "x": k(0), **({"f": k([f, f])} if f else {})}

add(0, [group(el(88), ball([white, red, dark(red)], 70, even(0, 360)))])
add(1, [group(el(88), ball([white, blue, dark(blue)], there(0, 95), -50))])
add(2, [group(el(88), ball([white, gold, red, dark(red)], there(-80, 80), 35))])
add(3, [group(el(72), ball([white, green, dark(green)], 80, even(360, 0), 46, "gs", w=k(18), lc=2, lj=2))])
add(4, [group(rc(90, 90, 18), ball([white, gold, blue, dark(blue)], 60, there(-140, -40), 64))])
if not plain:
    fill = group(rc(110, 110), ball([gold, red, blue], 40, -90, 70))
    for i, mode in enumerate("asidf"):  # add, subtract, intersect, darken, difference
        add(5 + i, [fill], hasMask=True, masksProperties=[mask("a", moving(30, -22)), mask(mode, moving(30, 22))])
    add(10, [fill], hasMask=True, masksProperties=[mask("l", moving(30, -22), 60), mask("l", moving(30, 22), 60)])
    add(11, [fill], hasMask=True, masksProperties=[mask("a", moving(30, -22), 60), mask("a", moving(30, 22), 60)])
    add(12, [fill], hasMask=True, masksProperties=[mask("a", oval(0, 0, 44)), mask("f", moving(22, 30), 100, 14)])
    add(13, [fill], hasMask=True, masksProperties=[mask("a", oval(0, 0, 44)), mask("f", oval(0, 0, 33)), mask("f", oval(0, 0, 22)), mask("f", moving(11, 20))])
    add(14, [fill], hasMask=True, masksProperties=[mask("a", oval(0, 0, 46), 100, 10), mask("d", moving(40, 26), 100, 0, True)])
rows = 1 if plain else 3
for i in range(5 * rows): add(i, [group(rc(110, 110, 14), fl(pale))])
layers.append({"ty": 1, "ind": len(layers) + 1, "sw": 600, "sh": 120 * rows, "sc": "#ffffff", "ip": 0, "op": 90, "st": 0, "sr": 1, "bm": 0, "ks": {"a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100)}})
out = sys.argv[-1] if sys.argv[-1].endswith(".json") else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/paint.json")
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 90, "w": 600, "h": 120 * rows, "nm": "paint", "ddd": 0, "assets": [], "layers": layers}, open(out, "w"), separators=(",", ":"))
