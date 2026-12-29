#!/usr/bin/env python3
"""Writes samples/expressions.json: a grid of small pictures that After Effects expressions move.

The letters are stored as shapes, taken from a TrueType font (default: Liberation Sans Bold,
SIL Open Font License). Needs fontTools. Usage: make_expressions.py [FONT.ttf]
"""
import json, os, sys
from glyphs import chars

path = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FRAMES = 120
def k(v, x=None): return {"a": 0, "k": v, **({"x": "var $bm_rt;\n" + x} if x else {})}
def an(*ks, x=None):
    keys = [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]
    return {"a": 1, "k": keys, **({"x": "var $bm_rt;\n" + x} if x else {})}

ink, red, blue, gold, green, pale = [.12, .12, .18], [.91, .24, .28], [.18, .42, .9], [.98, .74, .2], [.15, .68, .52], [.95, .95, .98]
def group(*items, nm="Group 1", **tr):
    return {"ty": "gr", "nm": nm, "it": [*items, {"ty": "tr", "a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), "sk": k(0), "sa": k(0), **tr}]}
el = lambda s, x=0, y=0, **o: {"ty": "el", "nm": "Ellipse Path 1", "d": 1, "p": k([x, y]), "s": k([s, s]), **o}
rc = lambda w, h, x=0, y=0, r=0, **o: {"ty": "rc", "nm": "Rectangle Path 1", "d": 1, "p": k([x, y]), "s": k([w, h]), "r": k(r), **o}
fl = lambda color, x=None: {"ty": "fl", "nm": "Fill 1", "c": k(color + [1], x), "o": k(100), "r": 1}
st = lambda c, w, **o: {"ty": "st", "nm": "Stroke 1", "c": k(c + [1]), "o": k(100), "w": k(w), "lc": 2, "lj": 2, **o}
slider = lambda nm, v: {"ty": 5, "nm": nm, "mn": "ADBE Slider Control", "np": 3, "en": 1, "ef": [{"ty": 0, "nm": "Slider", "mn": "ADBE Slider Control-0001", "v": v}]}
colored = lambda nm, v: {"ty": 5, "nm": nm, "mn": "ADBE Color Control", "np": 3, "en": 1, "ef": [{"ty": 2, "nm": "Color", "mn": "ADBE Color Control-0001", "v": k(v + [1])}]}

layers = []
def at(cell): return 75 + 150 * (cell % 4), 75 + 150 * (cell // 4)
def add(cell, nm, shapes=None, dx=0, dy=0, **o):
    x, y = at(cell)
    ks = {"a": k([0, 0, 0]), "p": k([x + dx, y + dy, 0]), "s": k([100, 100, 100]), "r": k(0), "o": k(100)}
    ks.update({q: o.pop(q) for q in list(ks) if q in o})
    layers.append({"ty": 4 if shapes else 3, "nm": nm, "ip": 0, "op": FRAMES, "st": 0, "sr": 1, "bm": 0, "ks": ks, **({"shapes": shapes} if shapes else {}), **o})
def words(cell, nm, text, size, x=None, dx=0, dy=0, **o):
    s = {"s": size, "f": "LiberationSans-Bold", "t": text, "ca": 0, "j": 2, "tr": 0, "lh": size * 1.2, "ls": 0, "fc": ink}
    add(cell, nm, dx=dx, dy=dy, **o)
    layers[-1].update(ty=5, t={"d": {"k": [{"s": s, "t": 0}], **({"x": "var $bm_rt;\n" + x} if x else {})}, "p": {}, "m": {"g": 1, "a": k([0, 0])}, "a": []})
def pos(cell, *ks, x=None):
    cx, cy = at(cell)
    return an(*[(t, [cx + a, cy + b, 0]) for t, (a, b) in ks], x=x)

# 0-3: the four ways to loop.
add(0, "Cycle", [group(rc(62, 62, r=14), fl(red)), ], r=an((0, 0), (30, 90), x="$bm_rt = loopOut('cycle');"))
add(1, "Ping-pong", [group(el(34), fl(blue))], p=pos(1, (0, (-40, 0)), (25, (40, 0)), x="$bm_rt = loopOut('pingpong');"))
add(2, "Offset", [group(rc(30, 30, r=5), fl(gold))], p=pos(2, (0, (-42, 36)), (20, (-28, 24)), x="$bm_rt = loopOut('offset');"), r=an((0, 0), (20, 90), x="$bm_rt = loopOut('offset');"))
add(3, "Continue", [group(el(26), fl(green))], p=pos(3, (0, (-44, -30)), (24, (-30, -20)), x="$bm_rt = loopOut('continue');"))
# 4: overshoot after the last keyframe, the most copied expression there is.
bounce = """var amp, freq, decay, n, t, v;
amp = 0.1; freq = 2.5; decay = 4;
n = 0;
if (numKeys > 0) {
    n = nearestKey(time).index;
    if (key(n).time > time) { n--; }
}
if (n == 0) { t = 0; } else { t = $bm_sub(time, key(n).time); }
if (n > 0) {
    v = velocityAtTime($bm_sub(key(n).time, $bm_div(thisComp.frameDuration, 10)));
    $bm_rt = $bm_sum(value, $bm_div($bm_mul($bm_mul(v, amp), Math.sin($bm_mul($bm_mul($bm_mul(freq, t), 2), Math.PI))), Math.exp($bm_mul(decay, t))));
} else { $bm_rt = value; }"""
straight = an((5, [0, 0, 100]), (18, [100, 100, 100]), (70, [100, 100, 100]), (80, [40, 40, 100]), x=bounce)
for q in straight["k"]: q["o"], q["i"] = {"x": [.3], "y": [.3]}, {"x": [.7], "y": [.7]}
add(4, "Overshoot", [group(rc(70, 70, r=35), fl(red)), ], s=straight)
# 5: sliders and colors on a null.
add(5, "Controls", ef=[slider("Size", an((0, 30), (60, 90), (119, 30))), colored("Tint", blue)])
add(5, "Controlled", [group(rc(10, 10, r=8, s=k([10, 10], "var s = thisComp.layer('Controls').effect('Size')('Slider');\n$bm_rt = [s, $bm_sub(120, s)];")),
                            fl(red, "$bm_rt = thisComp.layer('Controls').effect('Tint')('Color');"))])
# 6: a tail that follows the layer above it, each one a little later.
add(6, "Lead", [group(el(24), fl(ink))], p=pos(6, (0, (-42, 26)), (30, (42, -26)), (60, (-42, -26)), (90, (42, 26)), (119, (-42, 26))))
for i in range(1, 7):
    add(6, f"Tail {i}", [group(el(24 - 3 * i), fl(red))], p=k([0, 0, 0], f"$bm_rt = thisComp.layer('Lead').transform.position.valueAtTime($bm_sub(time, {i * .06:.2f}));"), o=k(100, f"$bm_rt = $bm_sub(100, $bm_mul({i}, 12));"))
# 7: a clock.
add(7, "Minutes", [group(rc(5, 40, 0, -20, 2), fl(ink))], r=k(0, "$bm_rt = $bm_mul(time, 90);"))
add(7, "Hours", [group(rc(7, 26, 0, -13, 3), fl(red))], r=k(0, "$bm_rt = $bm_div(thisComp.layer('Minutes').transform.rotation, 12);"))
add(7, "Face", [group(el(96), st(ink, 5), fl([1, 1, 1]))])
# 8: a path made of points.
wave = """var p = [], i, n = 9;
for (i = 0; i < n; i++) { p.push([$bm_sum(-48, i * 12), Math.sin(i * 0.9 + time * 5) * 22]); }
$bm_rt = createPath(p, [], [], false);"""
flat = {"i": [[0, 0]] * 2, "o": [[0, 0]] * 2, "v": [[-48, 0], [48, 0]], "c": False}
add(8, "Wave", [group({"ty": "sh", "nm": "Path 1", "ks": k(flat, wave)}, st(blue, 6))])
# 9: a number that counts.
words(9, "Counter", "0", 40, "$bm_rt = String(Math.round(ease(time, 0, 3, 0, 2027)));", dy=14)
# 10: text that types itself.
words(10, "Typed", "Text", 28, "var s = 'Blood', n = Math.floor(linear(time, 0.2, 2, 0, s.length));\n$bm_rt = $bm_sum(s.substr(0, n), time % 0.5 < 0.25 ? '_' : '');", dy=10)
# 11: a ring that fills with the angle of another layer.
add(11, "Dial", [group(rc(6, 30, 0, -30, 3), fl(ink))], r=an((0, 0), (60, 300), (119, 40)))
add(11, "Ring", [group(el(90), {"ty": "tm", "nm": "Trim Paths 1", "s": k(0), "o": k(0), "m": 1, "e": k(100, "$bm_rt = $bm_div($bm_mul(thisComp.layer('Dial').transform.rotation, 100), 360);")}, st(green, 9))])
# 12: copies in one line of math.
for i in range(5):
    add(12, f"Bar {i + 1}", [group(rc(12, 10, r=4, s=k([12, 10], f"var h = $bm_sum(40, $bm_mul(30, Math.sin($bm_sum($bm_mul(time, 6), {i * .8:.1f}))));\n$bm_rt = [12, h];")), fl(gold))], dx=-40 + 20 * i)
# 13: turned by one keyframed layer through a shape's own transform.
add(13, "Square", [group(rc(60, 60, r=6), fl(blue), nm="Box", r=an((0, 0), (119, 180)))])
add(13, "Copy", [group(rc(26, 26, r=4), fl(pale))], r=k(0, "$bm_rt = $bm_mul(thisComp.layer('Square').content('Box').transform.rotation, -2);"))
# 14: slower frames, and choices.
add(14, "Steps", [group(rc(60, 24, r=6), fl(red, "posterizeTime(2);\nswitch (Math.floor($bm_mul(time, 2)) % 3) { case 0: $bm_rt = [0.91,0.24,0.28,1]; break; case 1: $bm_rt = [0.98,0.74,0.2,1]; break; default: $bm_rt = [0.15,0.68,0.52,1]; }"))],
    r=k(0, "posterizeTime(4);\n$bm_rt = $bm_mul(time, 45);"))
# 15: a point carried from a child to the composition.
add(15, "Arm", [group(rc(8, 44, 0, -22, 4), fl(ink))], r=an((0, -60), (60, 60), (119, -60)))
arm = len(layers)
add(15, "Hand", [group(el(18), fl(red))], p=k([0, 0, 0], "var l = thisComp.layer('Arm');\n$bm_rt = l.toComp([0, -44, 0]);"))
for c in range(16): add(c, f"Card {c + 1}", [group(rc(138, 138, r=16), fl(pale))])
layers.append({"ty": 1, "nm": "Paper", "sw": 600, "sh": 600, "sc": "#ffffff", "ip": 0, "op": FRAMES, "st": 0, "sr": 1, "bm": 0, "ks": {"a": k([0, 0, 0]), "p": k([0, 0, 0]), "s": k([100, 100, 100]), "r": k(0), "o": k(100)}})
for i, l in enumerate(layers): l["ind"] = i + 1
used = sorted(set("Blood_0123456789"))
fonts = {"list": [{"fName": "LiberationSans-Bold", "fFamily": "Liberation Sans", "fStyle": "Bold", "ascent": 72.9, "origin": 0}]}
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": FRAMES, "w": 600, "h": 600, "nm": "expressions", "ddd": 0, "assets": [], "fonts": fonts, "chars": chars(path, "Liberation Sans", "Bold", used), "layers": layers},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/expressions.json"), "w"), separators=(",", ":"))
