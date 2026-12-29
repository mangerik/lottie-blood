#!/usr/bin/env python3
"""reference.py SAMPLE.json OUT_DIR FRAME,FRAME,...: draws frames with lottie-web's SVG player.

Set CHROME to a Chrome or Chromium binary (headless shell works) and LOTTIE_JS to
lottie_svg.min.js from lottie-web 5.12.2. CHROME_FLAGS adds browser flags.
"""
import base64, json, os, re, subprocess, sys

source, out, frames = sys.argv[1:4]
frames = [int(f) for f in frames.split(",")]
data = json.load(open(source))
os.makedirs(out, exist_ok=True)
page = """<!doctype html><body style="margin:0"><div id="box" style="width:%dpx;height:%dpx"></div>
<script>%s</script><script>
onload = async () => {
  const say = text => { const p = document.createElement('p'); p.textContent = text; document.body.append(p); };
  try {
    const box = document.getElementById('box'), w = box.clientWidth, h = box.clientHeight;
    const player = lottie.loadAnimation({container: box, renderer: 'svg', loop: false, autoplay: false, animationData: %s});
    await new Promise(r => setTimeout(r, 50));
    for (const f of %s) {
      player.goToAndStop(f, true);
      const svg = box.querySelector('svg').cloneNode(true);
      svg.setAttribute('width', w); svg.setAttribute('height', h);
      const img = new Image();
      img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(svg));
      await img.decode();
      const c = document.createElement('canvas'); c.width = w; c.height = h;
      c.getContext('2d').drawImage(img, 0, 0);
      say('FRAME ' + f + ' ' + c.toDataURL() + ' END');
    }
  } catch (e) { say('ERR ' + e); }
};
</script>""" % (data["w"], data["h"], open(os.environ["LOTTIE_JS"], encoding="utf-8").read(),
               json.dumps(data).replace("<", "\\u003c"), json.dumps(frames))
path = os.path.abspath(os.path.join(out, "reference.html"))
open(path, "w", encoding="utf-8").write(page)
try:
    run = subprocess.run([os.environ["CHROME"], "--headless", "--disable-gpu", *os.environ.get("CHROME_FLAGS", "").split(),
                          "--virtual-time-budget=20000", "--dump-dom", "file://" + path],
                         capture_output=True, text=True, timeout=60)
finally:
    os.remove(path)
found = re.findall(r"FRAME (\d+) data:image/png;base64,(\S+) END", run.stdout)
for f, png in found:
    open(os.path.join(out, f + ".png"), "wb").write(base64.b64decode(png))
print(f"{os.path.basename(source)}: {len(found)} of {len(frames)} frames")
if len(found) != len(frames):
    sys.exit("\n".join(re.findall(r"<p>(ERR [^<]*)", run.stdout)) or run.stderr[-800:])
