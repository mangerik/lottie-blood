#!/usr/bin/env python3
"""compare.py OURS_DIR REF_DIR [SHEET.png]: per-frame difference, both drawn over white."""
import sys, os, numpy as np
from PIL import Image

def load(p):
    a = np.asarray(Image.open(p).convert("RGBA")).astype(float)
    k = a[..., 3:] / 255
    return a[..., :3] * k + 255 * (1 - k)

def ssim(a, b, w=8):
    """Mean SSIM of luma over 8x8 blocks."""
    y = np.array([.299, .587, .114]); a, b = a @ y, b @ y
    h, v = a.shape[0] // w * w, a.shape[1] // w * w
    f = lambda m: m[:h, :v].reshape(h // w, w, v // w, w).swapaxes(1, 2).reshape(-1, w * w)
    a, b = f(a), f(b); ma, mb = a.mean(1), b.mean(1)
    c = ((a - ma[:, None]) * (b - mb[:, None])).mean(1)
    return (((2*ma*mb + 6.5) * (2*c + 58.5)) / ((ma**2 + mb**2 + 6.5) * (a.var(1) + b.var(1) + 58.5))).mean()

ours, ref = sys.argv[1:3]; rows = []; worst = 1
for f in sorted(os.listdir(ref), key=lambda n: (len(n), n)):
    if not f.endswith(".png"): continue
    a, b = load(f"{ours}/{f}"), load(f"{ref}/{f}")
    d = np.abs(a - b).max(2); s = ssim(a, b); worst = min(worst, s)
    print(f"{f:>9}  ssim {s:.4f}  mean diff {d.mean():.3f}  pixels off by >32: {100*(d > 32).mean():.3f}%")
    rows.append(np.hstack([a, b, 255 - np.repeat(d[..., None], 3, 2)]))
print(f"worst ssim {worst:.4f}")
if len(sys.argv) > 3:
    im = Image.fromarray(np.vstack(rows).clip(0, 255).astype("uint8")); im.thumbnail((1500, 1500)); im.save(sys.argv[3])
