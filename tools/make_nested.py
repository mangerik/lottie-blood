#!/usr/bin/env python3
"""Writes samples/nested.json: a carousel of cards, each a collapsed precomp inside another, around layers outside it."""
import json, os, sys

W, H, END, R = 600, 360, 120, 185
k = lambda v: {"a": 0, "k": v}
def an(*ks, ease=.4): return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [ease], "y": [ease and 0]}, "i": {"x": [1 - ease], "y": [1]}} for t, v in ks]}
even = lambda a, b: an((0, a), (END, b), ease=0)
tr = {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0)}
group = lambda *i: {"ty": "gr", "it": [*i, tr]}
el = lambda s: {"ty": "el", "d": 1, "p": k([0, 0]), "s": k([s, s])}
rc = lambda w, h, r=0, x=0, y=0: {"ty": "rc", "d": 1, "p": k([x, y]), "s": k([w, h]), "r": k(r)}
fl = lambda c, o=100: {"ty": "fl", "c": k(c + [1]), "o": k(o), "r": 1}
st = lambda c, w: {"ty": "st", "c": k(c + [1]), "o": k(100), "w": k(w), "lc": 2, "lj": 2}
v = lambda x: x if isinstance(x, dict) else k(list(x) if isinstance(x, tuple) else x)

def layer(ty, p, a=(0, 0, 0), rx=0, ry=0, rz=0, o=100, ddd=1, **more):
    turn = {"rx": v(rx), "ry": v(ry), "rz": v(rz), "or": k([0, 0, 0])} if ddd else {"r": v(rz)}
    return {"ty": ty, "ip": 0, "op": END, "st": 0, "sr": 1, "bm": 0, "ddd": ddd, **more,
            "ks": {"o": v(o), "p": v(p), "a": v(a), "s": k([100, 100, 100]), **turn}}
numbered = lambda *layers: [{**l, "ind": i + 1} for i, l in enumerate(layers)]
shape = lambda p, *items, **more: layer(4, p, shapes=[group(*items)], **more)

white, ink = [1, 1, 1], [.2, .24, .38]
colors = [[.93, .56, .47], [.36, .62, .67], [.95, .76, .45]]
# A card 100 by 130, with a ball and a tag that float in front of it. The tag reaches past the card's edge.
def card(c):
    return numbered(shape((92, 22, -34), el(34), fl(ink)), shape((50, 52, -20), el(50), fl(white)),
                    shape((50, 108, -8), rc(56, 9, 4.5), fl(white, 80)), shape((50, 65, 0), rc(100, 130, 14), fl(c)))
assets = [{"id": f"card{i}", "layers": card(c)} for i, c in enumerate(colors)]
assets.append({"id": "wheel", "layers": numbered(*(
    layer(0, (W / 2, H / 2, 0), (50, 65, R), ry=i * 60, ct=1, refId=f"card{i % 3}", w=100, h=130) for i in range(6)))})
layers = numbered(
    layer(13, an((0, [180, 20, -760]), (END / 2, [420, 90, -760]), (END, [180, 20, -760])), (W / 2, H / 2 + 5, 0), pe=k(720)),
    layer(0, (W / 2, H / 2, 0), (W / 2, H / 2, 0), ry=even(0, 180), rz=an((0, -5), (END / 2, 5), (END, -5)), ct=1, refId="wheel", w=W, h=H),
    shape((W / 2, H / 2 + 28, 0), el(440), el(300), st([.62, .67, .83], 5), rx=90),
    shape((W / 2, H / 2 + 28, 0), el(520), fl([.62, .67, .83], 45), rx=90),
    shape((W / 2, H / 2 - 20, 0), el(120), st(white, 9), fl([.52, .5, .72]), ry=even(0, -180)),
    layer(1, (0, 0, 0), ddd=0, sw=W, sh=H, sc="#f3f1ee"))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/nested.json")
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": END, "w": W, "h": H, "nm": "nested", "ddd": 1, "assets": assets, "layers": layers}, open(out, "w"), separators=(",", ":"))
