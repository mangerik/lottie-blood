#!/usr/bin/env bash
# Builds build/lottie.wasm and build/player.html, a demo page that works from disk.
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p build
blood build lottie_web --release --opt 3 --emit cdylib --target wasm32-unknown-unknown -o build/lottie.wasm
python3 - <<'P'
import base64, json
read = lambda p: open(p, encoding="utf-8").read()
names = {"Ninja": "adrock", "2016": "happy2016", "Gatin": "gatin", "Features": "features", "Images": "images", "Text": "text"}
data = json.dumps({k: read(f"samples/{v}.json") for k, v in names.items()}, ensure_ascii=False).replace("<", "\\u003c")
page = read("web/demo.html").replace("@PLAYER@", read("web/player.js").replace("export class", "class"))
page = page.replace("@WASM@", base64.b64encode(open("build/lottie.wasm", "rb").read()).decode()).replace("@SAMPLES@", data)
open("build/player.html", "w", encoding="utf-8").write(page)
print("build/player.html", len(page) // 1024, "KB")
P
