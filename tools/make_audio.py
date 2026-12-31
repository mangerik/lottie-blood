#!/usr/bin/env python3
"""Writes samples/audio.json: sounds tied to what moves, so that sync can be seen and measured. Needs NumPy."""
import base64, io, json, os, wave
import numpy as np

RATE = 22050
k = lambda v: {"a": 0, "k": v}
def an(*ks, ease=False):
    o, i = ({"x": [.4], "y": [0]}, {"x": [.6], "y": [1]}) if ease else ({"x": [0], "y": [0]}, {"x": [1], "y": [1]})
    return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": o, "i": i} for t, v in ks]}
def uri(sound):
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(sound, -1, 1) * 32767).astype("<i2").tobytes())
    return "data:audio/wav;base64," + base64.b64encode(b.getvalue()).decode()
time = lambda s: np.arange(int(s * RATE)) / RATE
def knock():
    t = time(.12); return .8 * np.sin(2 * np.pi * (220 * t + 9 * (1 - np.exp(-t * 60)))) * np.exp(-t * 35)
def bell():
    t = time(.9); fade = np.minimum(1, (.9 - t) * 20)
    return fade * sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((880, .4, 4), (1760, .15, 6), (2637, .08, 9)))
def slide():
    t = time(.6); return .3 * np.sin(2 * np.pi * (300 * t + 500 * t * t)) * np.minimum(1, np.minimum(t, .6 - t) * 40)

def ks(**o): return {"a": k([0, 0]), "p": k([0, 0]), "s": k([100, 100]), "r": k(0), "o": k(100), **o}
def base(ty, name, ip, op, st=0, **more): return {"ty": ty, "nm": name, "ip": ip, "op": op, "st": st, "sr": 1, "bm": 0, "ks": ks(), **more}
def sound(name, ref, ip, op, volume=k([100, 100]), **more): return base(6, name, ip, op, ip, refId=ref, au={"lv": volume}, **more)
def shape(name, kind, color, op, w, h, **o):
    form = {"ty": kind, "p": k([0, 0]), "s": k([w, h]), "r": k(8)}
    return base(4, name, 0, op, shapes=[{"ty": "gr", "it": [form, {"ty": "fl", "c": k(color), "o": k(100), "r": 1}, {"ty": "tr", **ks()}]}], ks=ks(**o))

W, H, END, FLOOR = 480, 270, 120, 200
hits = [15, 45, 75, 105]; x = lambda f: 60 + 360 * f / END
layers = []
# A ball that knocks each time it lands, heard from the side it is on.
way = []
for n, f in enumerate([0] + hits):
    way.append({"t": f, "s": [FLOOR - 14 if n else 90], "h": 0, "o": {"x": [0], "y": [.6 if n else 0]}, "i": {"x": [.6 if n else 1], "y": [1 if n else .6]}})
    if n and f + 15 < END: way.append({"t": f + 15, "s": [80], "o": {"x": [.4], "y": [0]}, "i": {"x": [1], "y": [.4]}})
layers.append(shape("Ball", "el", [.93, .35, .05, 1], END, 28, 28, p={"s": True, "x": an((0, x(0)), (END, x(END))), "y": {"a": 1, "k": way}}))
for f in hits: layers.append(sound("Knock", "knock", f, f + 6, k([round(100 * (1 - f / END)), round(100 * f / END)])))
# The same precomp twice: a light with a bell, the second time at half the speed.
layers += [base(0, "Bell", 30, 60, 30, refId="bell-light", w=W, h=H, ks=ks(p=k([-120, 0]))),
           base(0, "Slow bell", 60, 120, 60, refId="bell-light", w=W, h=H, ks=ks(p=k([120, 0])))]
layers[-1]["sr"] = 2
# A bar that is as wide as the slide sound is far, forwards and then backwards, while it fades out.
layers += [sound("Slide", "slide", 78, 114, an((78, [80, 80]), (114, [20, 20])), tm=an((78, 0), (96, .6), (114, 0))),
           shape("Bar", "rc", [.05, .36, .39, 1], END, 480, 10, p=k([240, 235]), s=an((78, [0, 100]), (96, [100, 100]), (114, [0, 100])), o=an((78, 80), (114, 20))),
           shape("Floor", "rc", [.8, .78, .74, 1], END, 480, 4, p=k([240, FLOOR + 2])),
           base(1, "Paper", 0, END, sw=W, sh=H, sc="#fffaf2")]
light = [sound("Ring", "bell", 0, 27), shape("Light", "el", [.98, .75, .15, 1], 30, 60, 60, p=k([240, 60]), o=an((0, 100), (27, 0)), s=an((0, [60, 60]), (27, [130, 130])))]
for l in light: l["op"] = 27
# Sounds have no picture, but the format gives every layer a transform.
for i, l in enumerate(layers): l["ind"] = i + 1
for i, l in enumerate(light): l["ind"] = i + 1
file = lambda i, s: {"id": i, "u": "", "p": uri(s), "e": 1}
assets = [file("knock", knock()), file("bell", bell()), file("slide", slide()), {"id": "bell-light", "layers": light}]
json.dump({"v": "5.9.6", "fr": 30, "ip": 0, "op": END, "w": W, "h": H, "nm": "audio", "ddd": 0, "assets": assets, "layers": layers},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/audio.json"), "w"))
