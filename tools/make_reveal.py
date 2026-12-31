#!/usr/bin/env python3
"""Writes samples/reveal.json: the effects stroke, levels, transform, set matte and radial wipe, one per cell.

With `--no-wipe` it leaves out the last row, which lottie-web does not draw, to compare the rest.
"""
import json, os, sys

plain = "--no-wipe" in sys.argv
k = lambda v: v if isinstance(v, dict) and "k" in v else {"a": 0, "k": v}
def an(*ks): return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]}
def there(a, b): return an((0, a), (50, b), (70, b), (90, a))
def group(*items): return {"ty": "gr", "it": [*items, {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0)}]}
el = lambda s, x=0, y=0: {"ty": "el", "d": 1, "p": k([x, y]), "s": k([s, s])}
rc = lambda w, h, r=0: {"ty": "rc", "d": 1, "p": k([0, 0]), "s": k([w, h]), "r": k(r)}
star = lambda a, b, r=0: {"ty": "sr", "sy": 1, "d": 1, "pt": k(5), "p": k([0, 0]), "r": k(r), "ir": k(b), "is": k(0), "or": k(a), "os": k(0)}
fl = lambda c: {"ty": "fl", "c": k(c + [1]), "o": k(100), "r": 1}
def fade(*colors): return {"ty": "gf", "t": 1, "o": k(100), "r": 1, "s": k([-42, -30]), "e": k([42, 30]), "g": {"p": len(colors), "k": k([v for i, c in enumerate(colors) for v in (i / (len(colors) - 1), *c)])}}
red, blue, gold, green, pale = [.91, .24, .28], [.18, .42, .9], [.98, .74, .2], [.15, .68, .52], [.95, .95, .98]
card = [group(el(26, -18, -16), fl([1, 1, 1])), group(rc(84, 76, 12), fade([.2, .12, .45], red, gold))]

def effect(ty, name, *values, kinds={}):
    return {"ty": ty, "nm": name, "en": 1, "ef": [{"ty": kinds.get(i, 0), "nm": "", "v": k(v)} for i, v in enumerate(values)]}
def stroke(color, size, start=0, end=100, space=0, style=1): return effect(22, "Stroke", 1, 0, 1, color + [1], size, .75, 1, start, end, space, style, kinds={0: 11, 3: 2})
def levels(all=(0, 1, 1, 0, 1), r=(0, 1, 1, 0, 1), g=(0, 1, 1, 0, 1), b=(0, 1, 1, 0, 1), a=(0, 1, 1, 0, 1)):
    return effect(24, "Pro Levels", 1, 0, 0, *all, 0, 0, *r, 0, 0, *g, 0, 0, *b, 0, 0, *a, 0)
def move(p=[0, 0], uniform=1, high=100, wide=100, skew=0, axis=0, turn=0, opacity=100): return effect(35, "Transform", [0, 0], p, uniform, high, wide, skew, axis, turn, opacity, 1, 0, 1, kinds={0: 3, 1: 3})
def wipe(part, start=0, way=1, feather=0): return effect(26, "Radial Wipe", part, start, [0, 0], way, feather, kinds={2: 3})

def curve(v, i=None, o=None, closed=False): return {"c": closed, "v": v, "i": i or [[0, 0]] * len(v), "o": o or [[0, 0]] * len(v)}
loop = curve([[-42, 14], [0, -20], [2, 26], [42, -14]], [[0, 0], [-26, 0], [18, 0], [-14, 22]], [[14, -40], [26, 0], [-24, 0], [0, 0]])
tick = curve([[-34, 0], [-10, 26], [36, -28]])
snail = curve([[0, 0], [14, 0], [0, 20], [-28, 0], [0, -36], [42, 0]], [[0, 0], [0, -9], [12, 0], [0, 15], [-20, 0], [0, -24]], [[0, -9], [0, 12], [-15, 0], [0, -20], [24, 0], [0, 0]])
h = 34 * .5523
ring = curve([[0, -34], [34, 0], [0, 34], [-34, 0]], [[-h, 0], [0, -h], [h, 0], [0, h]], [[h, 0], [0, h], [-h, 0], [0, -h]], True)
def along(path): return {"hasMask": True, "masksProperties": [{"inv": False, "mode": "n", "pt": k(path), "o": k(100), "x": k(0), "nm": "path"}]}

layers = []
def add(cell, shapes, **o):
    at = [60 + 120 * (cell % 5), 60 + 120 * (cell // 5)]
    ks = {"a": k([0, 0]), "p": k(at), "s": k([100, 100]), "r": k(0), "o": k(100)}
    ks.update({q: k(o.pop(q)) for q in list(ks) if q in o})
    layers.append({"ty": 4, "ind": len(layers) + 1, "ip": 0, "op": 90, "st": 0, "sr": 1, "bm": 0, "ks": ks, "shapes": shapes, **o})
    return layers[-1]["ind"]

add(0, card, ef=[stroke(blue, 4, 0, there(0, 100), 0, 2)], **along(loop))
add(1, [group(el(92), fl(green))], ef=[stroke([1, 1, 1], 6, 0, there(0, 100))], **along(tick))
add(2, card, ef=[stroke(red, 13, 0, there(0, 100), 0, 3)], **along(snail))
add(3, card, ef=[stroke([1, 1, 1], 3, 0, there(5, 100), 120)], **along(ring))
add(4, card, ef=[stroke(gold, 5, there(0, 80), 100, 0, 2)], **along(ring))
add(5, card, ef=[levels((there(0, .4), there(1, .7), 1, 0, 1))])
add(6, card, ef=[levels(r=(0, 1, 1, there(0, 1), there(1, 0)), b=(0, 1, there(1, 3), 0, 1))])
add(7, card, ef=[move(uniform=0, high=there(100, 40), wide=there(100, 110), turn=there(0, 180))])
add(8, card, ef=[move(p=there([-14, 0], [14, 0]), skew=there(-25, 25), high=70), move(turn=there(0, 25), opacity=there(100, 60))])
hole = add(9, [group(star(46, 20), fl(red))], hd=True, r=there(0, 144), s=there([60, 60], [110, 110]))
add(9, card, ef=[effect(28, "Set Matte", hole, 4, 0, 1, 1, 1, kinds={0: 10})])
if not plain:
    add(10, card, ef=[wipe(there(100, 0))])
    add(11, [group(el(92), fl(blue))], ef=[wipe(there(100, 25), 45, 1)])
    add(12, card, ef=[wipe(there(100, 0), 180, 3)])
    add(13, [group(star(48, 22), fl(gold))], ef=[wipe(there(100, 0), 0, 2, 24)])
    add(14, [group(el(92), fl(green))], ef=[stroke([1, 1, 1], 6, 0, 100), wipe(there(100, 0), -90, 3, 10)], **along(tick))
cells = 10 if plain else 15
for i in range(cells): add(i, [group(rc(110, 110, 14), fl(pale))])
layers.append({"ty": 1, "ind": len(layers) + 1, "sw": 600, "sh": 24 * cells, "sc": "#ffffff", "ip": 0, "op": 90, "st": 0, "sr": 1, "bm": 0, "ks": {"a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100)}})
out = sys.argv[-1] if sys.argv[-1].endswith(".json") else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/reveal.json")
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 90, "w": 600, "h": 24 * cells, "nm": "reveal", "ddd": 0, "assets": [], "layers": layers}, open(out, "w"), separators=(",", ":"))
