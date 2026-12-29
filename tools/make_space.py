#!/usr/bin/env python3
"""Writes samples/space.json: a cube, a floor and cards in space, seen by a moving camera."""
import json, os

k = lambda v: {"a": 0, "k": v}
def an(*ks): return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]}
def even(*ks):  # lottie-web turns orientations at an even speed, whatever the easing says
    out = an(*ks)
    for key in out["k"]: key["o"], key["i"] = {"x": 0, "y": 0}, {"x": 1, "y": 1}
    return out
tr = {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0)}
group = lambda *i: {"ty": "gr", "it": [*i, tr]}
el = lambda s, x=0, y=0: {"ty": "el", "d": 1, "p": k([x, y]), "s": k([s, s])}
rc = lambda w, h, r=0: {"ty": "rc", "d": 1, "p": k([0, 0]), "s": k([w, h]), "r": k(r)}
fl = lambda c: {"ty": "fl", "c": k(c + [1]), "o": k(100), "r": 1}
st = lambda c, w: {"ty": "st", "c": k(c + [1]), "o": k(100), "w": k(w), "lc": 2, "lj": 2}
gf = lambda a, b, w: {"ty": "gf", "t": 1, "o": k(100), "r": 1, "s": k([-w, 0]), "e": k([w, 0]), "g": {"p": 2, "k": k([0, *a, 1, *b])}}
W, H, layers = 640, 480, []
def add(ty, p, a=(0, 0, 0), rx=0, ry=0, rz=0, orient=(0, 0, 0), ddd=1, **o):
    v = lambda x: x if isinstance(x, dict) else k(list(x) if isinstance(x, tuple) else x)
    ks = {"o": k(o.pop("o", 100)), "p": v(p), "a": v(a), "s": k([100, 100, 100])}
    ks.update({"rx": v(rx), "ry": v(ry), "rz": v(rz), "or": v(orient)} if ddd else {"r": v(rz)})
    layers.append({"ty": ty, "ind": len(layers) + 1, "ip": 0, "op": 90, "st": 0, "sr": 1, "bm": 0, "ddd": ddd, "ks": ks, **o})
    return layers[-1]

camera = add(13, an((0, [120, 60, -620]), (89, [560, 120, -560])), an((0, [320, 260, 0]), (89, [320, 260, 0])), pe=k(620))
spin = add(3, (300, 250, 0), rx=an((0, 0), (89, 60)), ry=an((0, 20), (89, 200)))
faces = [((0, 0, -60), (0, 0, 0)), ((0, 0, 60), (0, 180, 0)), ((-60, 0, 0), (0, 90, 0)), ((60, 0, 0), (0, 270, 0)), ((0, -60, 0), (270, 0, 0)), ((0, 60, 0), (90, 0, 0))]
for i, (p, turn) in enumerate(faces):
    c = [[.95, .35, .3], [.98, .7, .25], [.25, .7, .6], [.2, .45, .8], [.55, .35, .75], [.9, .5, .65]][i]
    add(4, p, orient=turn, parent=spin["ind"], shapes=[group(el(52), fl([1, 1, 1])), group(el(78), st([1, 1, 1], 5)), group(rc(120, 120), fl(c))])
add(4, (500, 230, 120), ry=an((0, -50), (89, 40)), orient=even((0, [0, 0, 0]), (89, [20, 30, 15])), shapes=[group(rc(130, 170, 18), gf([.1, .15, .4], [.95, .5, .4], 65))])
add(1, (110, 250, 200), (60, 80, 0), ry=35, rz=10, sw=120, sh=160, sc="#f2c14e", o=80)
add(4, (320, 345, 120), rx=90, shapes=[group(el(420), el(330), el(240), st([.35, .4, .55], 6)), group(rc(620, 620, 40), gf([.82, .86, .93], [.93, .9, .97], 310))])
add(4, (W / 2, H / 2, 0), ddd=0, shapes=[group(rc(W, H), fl([.97, .97, .99]))])
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 90, "w": W, "h": H, "nm": "space", "ddd": 1, "assets": [], "layers": layers},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/space.json"), "w"))
