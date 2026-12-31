#!/usr/bin/env bash
# Builds build/lottie.wasm and build/player.html, a demo page that works from disk.
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p build
blood build lottie_web --release --opt s --emit cdylib --target wasm32-unknown-unknown -o build/lottie.wasm
python3 - <<'P'
import base64, json
read = lambda p: open(p, encoding="utf-8").read()
def sample(name):
    """The sample, with the images beside it moved inside."""
    d = json.loads(read(f"samples/{name}.json"))
    for a in d.get("assets", []):
        if "p" in a and not a.get("e"):
            kind = "jpeg" if a["p"].endswith("jpg") else a["p"].rsplit(".", 1)[1]
            a.update(p=f"data:image/{kind};base64," + base64.b64encode(open("samples/" + a["u"] + a["p"], "rb").read()).decode(), u="", e=1)
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))
names = {"Promo": "promo", "Ninja": "adrock", "Happy 2027": "happy2027", "Gatin": "gatin", "Features": "features", "Images": "images", "Text": "text", "Effects": "effects", "Space": "space", "Crossing": "crossing", "Nested 3D": "nested", "Expressions": "expressions", "Shapes": "shapes", "Modifiers": "modifiers", "Gradients and masks": "paint", "Text on paths": "textpath", "Audio": "audio", "Letters": "letters", "Reveals": "reveal"}
data = json.dumps({k: sample(v) for k, v in names.items()}, ensure_ascii=False).replace("<", "\\u003c")
page = read("web/demo.html").replace("@PLAYER@", read("web/player.js").replace("export class", "class"))
page = page.replace("@WASM@", base64.b64encode(open("build/lottie.wasm", "rb").read()).decode()).replace("@SAMPLES@", data)
open("build/player.html", "w", encoding="utf-8").write(page)
print("build/player.html", len(page) // 1024, "KB")
P
