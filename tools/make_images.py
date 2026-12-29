#!/usr/bin/env python3
"""Writes samples/images.json: image layers in several formats, sizes and positions. Needs Pillow and NumPy."""
import base64, io, json, os
import numpy as np
from PIL import Image, ImageDraw

k = lambda v: {"a": 0, "k": v}
def an(*ks):
    return {"a": 1, "k": [{"t": t, "s": v if isinstance(v, list) else [v], "o": {"x": [.4], "y": [0]}, "i": {"x": [.6], "y": [1]}} for t, v in ks]}
def scene(w, h):
    """A sunset over hills, drawn at twice the size and reduced."""
    W, H = w * 2, h * 2
    y = np.linspace(0, 1, H)[:, None, None]
    sky = np.array([70, 40, 120]) * (1 - y) + np.array([255, 150, 70]) * y
    im = Image.fromarray(np.broadcast_to(sky, (H, W, 3)).astype("uint8").copy())
    d = ImageDraw.Draw(im)
    d.ellipse([W * .55, H * .3, W * .55 + H * .3, H * .6], fill=(255, 235, 170))
    for level, color in ((.62, (150, 60, 90)), (.74, (90, 35, 75)), (.86, (40, 18, 50))):
        x = np.linspace(0, 1, 80)
        top = level + .06 * np.sin(x * 9 + level * 40) + .025 * np.sin(x * 23)
        d.polygon([(a * W, b * H) for a, b in zip(x, top)] + [(W, H), (0, H)], fill=color)
    return im.resize((w, h), Image.LANCZOS)
def badge(s):
    im = Image.new("RGBA", (s * 4, s * 4)); d = ImageDraw.Draw(im); n = s * 4
    d.ellipse([0, 0, n - 1, n - 1], fill=(230, 50, 60, 255)); d.ellipse([n * .12] * 2 + [n * .88] * 2, fill=(255, 255, 255, 110))
    d.polygon([(n * .4, n * .28), (n * .4, n * .72), (n * .76, n * .5)], fill=(255, 255, 255, 255))
    return im.resize((s, s), Image.LANCZOS)
def uri(im, kind, **o):
    b = io.BytesIO(); im.save(b, kind, **o)
    return f"data:image/{kind.lower()};base64," + base64.b64encode(b.getvalue()).decode()
photo, mark = scene(480, 320), badge(120)
asset = lambda i, w, h, p: {"id": i, "w": w, "h": h, "u": "", "p": p, "e": 1}
assets = [asset("jpeg", 480, 320, uri(photo, "JPEG", quality=88)), asset("webp", 480, 320, uri(photo, "WEBP", quality=88)),
          asset("png", 120, 120, uri(mark, "PNG")), asset("crop", 200, 200, uri(scene(300, 150), "JPEG", quality=90)),
          asset("tiny", 8, 8, uri(badge(8), "PNG"))]
size = {a["id"]: (a["w"], a["h"]) for a in assets}
def layer(ref, x, y, **ks):
    w, h = size[ref]
    return {"ty": 2, "refId": ref, "ip": 0, "op": 60, "st": 0, "sr": 1, "bm": 0,
            "ks": {"a": k([w / 2, h / 2]), "p": k([x, y]), "s": k([100, 100]), "r": k(0), "o": k(100), **ks}}
layers = [layer("png", 110, 100, r=an((0, 0), (60, 90))), layer("png", 260, 100, s=an((0, [100, 100]), (60, [25, 25]))),
          layer("tiny", 380, 100, s=k([1200, 1200])), layer("png", 500, 100, o=an((0, 100), (60, 20)), s=k([-80, 80])),
          layer("jpeg", 150, 290, s=k([50, 50])), layer("webp", 420, 290, s=k([50, 50]), r=k(-8)),
          layer("crop", 110, 480, s=k([80, 80])), layer("jpeg", 260, 480, s=an((0, [25, 25]), (60, [12, 40]))), layer("webp", 450, 480, s=k([40, 40]))]
r = 150
layers[-1].update(hasMask=True, masksProperties=[{"mode": "a", "inv": False, "o": k(100), "x": k(0), "pt": k({"c": True, "v": [[240, 160 - r], [240 + r, 160], [240, 160 + r], [240 - r, 160]], "i": [[-83, 0], [0, -83], [83, 0], [0, 83]], "o": [[83, 0], [0, 83], [-83, 0], [0, -83]]})}])
for i, l in enumerate(layers): l["ind"] = i + 1
json.dump({"v": "5.7.0", "fr": 30, "ip": 0, "op": 60, "w": 600, "h": 600, "nm": "images", "ddd": 0, "assets": assets, "layers": layers},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../samples/images.json"), "w"))
