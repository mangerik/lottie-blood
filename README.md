<div align="center">

# Lottie Blood

**Render Lottie animations to video, or play them in the browser, with one small engine written in [Blood](https://blood-lang.org).**

[![License: MIT](https://img.shields.io/badge/license-MIT-a3142a)](LICENSE)
![Blood 0.0.26](https://img.shields.io/badge/blood-0.0.26-5e0818)
![Status: prototype](https://img.shields.io/badge/status-prototype-ffd23f)

<img src="docs/preview.gif" alt="An animated HAPPY 2016 title, rendered from a Lottie file by Lottie Blood" width="720">

**[Try the live demo](https://mangerik.github.io/lottie-blood/)**

</div>

Lottie Blood reads [Lottie](https://lottie.github.io) (Bodymovin) JSON and draws every frame itself, on the CPU. The command line tool needs no browser. The same code compiles to a WebAssembly module for the web.

- **Video from the command line.** MP4, GIF, WebM with transparency, or single PNG frames.
- **Small on the web.** The module is about 140 KB gzipped and imports nothing.
- **Checked against lottie-web.** Frames are compared with the reference player, pixel by pixel.
- **Honest about gaps.** The tool lists features a file uses that it cannot draw yet.

> [!NOTE]
> This is an early prototype, and Blood itself is pre-alpha. Expect breaking changes. See [what is supported](#feature-support) before relying on it.

## Contents

[Getting started](#getting-started) · [Command line](#command-line) · [Browser](#browser) · [Feature support](#feature-support) · [Accuracy](#accuracy) · [Speed](#speed) · [Development](#development) · [License](#license)

## Getting started

You need:

- [Blood](https://blood-lang.org) 0.0.26
- Clang 16 or newer, and LLD (`sudo apt install clang lld` on Debian and Ubuntu)
- [FFmpeg](https://ffmpeg.org), to write video files

```sh
git clone https://github.com/mangerik/lottie-blood
cd lottie-blood
mkdir -p build
blood build lottie.main --release -o build/lottie
./build/lottie render samples/adrock.json adrock.mp4
```

It has been built and tested on Linux x86-64.

## Command line

| Command | What it does |
|---|---|
| `lottie info FILE.json` | Prints size, frame rate and length, and any unsupported features |
| `lottie frame FILE.json N OUT.png` | Saves frame `N`, counted from 0, with transparency |
| `lottie render FILE.json OUT` | Writes the whole animation as `.mp4`, `.webm` or `.gif` |

WebM keeps transparency. MP4 and GIF are drawn on white.

Images can be inside the JSON or beside it. Files are only read from the animation's own folder and the folders in it.

## Browser

The [live demo](https://mangerik.github.io/lottie-blood/) runs entirely in your browser. Files you open in it are not uploaded. To build it yourself:

```sh
tools/build_web.sh
```

This writes two files:

- `build/player.html`: a demo player in a single file. Open it from disk and drop in your own animations, along with any image files they use.
- `build/lottie.wasm`: the engine, for use with [`web/player.js`](web/player.js).

```js
import { LottieModule, LottiePlayer } from "./player.js";

const lottie = await LottieModule.load("lottie.wasm");
const player = new LottiePlayer(lottie, document.querySelector("canvas"), jsonText);
await player.loadImages(new URL("animations/", document.baseURI));   // only needed when the animation has images
player.play();
```

| Member | Purpose |
|---|---|
| `play()`, `pause()` | Control playback |
| `seek(frame)` | Go to a frame, which may be fractional |
| `resize(width, height)` | Redraw at a new pixel size, so shapes stay sharp |
| `loadImages(base)` | Load images inside the file and, given a `base` URL, ones beside it. Resolves to the ids that failed |
| `setImage(id, blob)` | Supply one image yourself |
| `speed`, `loop` | Playback rate, and whether to repeat |
| `info` | Size, frame rate, frame count, warnings and images still to load |
| `close()` | Free the animation's memory |

The player is an `EventTarget` that sends `frame` and `state` events.

## Feature support

| Area | Supported | Not yet |
|---|---|---|
| **Layers** | Shape, solid, null, precomp, image (PNG, JPEG, WebP) | Text, audio, camera |
| **Shapes** | Path, rectangle, ellipse, star, polygon, group, repeater, rounded corners | Merge paths, other path modifiers |
| **Paint** | Fill, stroke, dashes, linear and radial gradients | Gradient highlight |
| **Animation** | Easing, hold, motion paths, trim paths, parenting, time remapping | Expressions, auto-orient |
| **Compositing** | Opacity, alpha and luma mattes, masks (add, subtract, intersect) | Blend modes, layer effects, mask expansion |
| **Transform** | Position, scale, rotation, anchor, skew | 3D |

## Accuracy

<img src="docs/comparison.png" alt="The same 25 test cells drawn by Lottie Blood and by lottie-web" width="100%">

Three to six frames of each sample are compared with the SVG player of lottie-web 5.12.2 in Chromium. SSIM is 1 when two images are identical.

| Sample | Size | Lowest SSIM |
|---|---|---|
| `gatin` | 800×800 | 0.9997 |
| `happy2016` | 1920×1080 | 0.9997 |
| `adrock` | 690×913 | 0.9995 |
| `images` | 600×600 | 0.9991 |
| `bodymovin` | 1820×275 | 0.9983 |

The picture above shows `features.json`, with one cell per feature. 23 of its 25 cells match. The other two are places where lottie-web itself is off:

- **First cell of the fourth row:** an inverted mask, which lottie-web only applies right of and below the layer's origin.
- **Last cell:** a repeater with a negative offset, where lottie-web draws two of the three copies on top of each other.

## Speed

Measured on a laptop with an 8-thread Intel Tiger Lake processor. Browser times are the best of three runs.

| Sample | Frames | To MP4, with encoding | In the browser, per frame |
|---|---|---|---|
| `gatin` | 80 | 0.6 s | 4.7 ms |
| `bodymovin` | 103 | 0.9 s | 4.0 ms |
| `happy2016` | 99 | 2.2 s | 9.8 ms |
| `adrock` | 392 | 2.6 s | 2.5 ms |

Drawing alone takes about as long as lottie-web's canvas player, so size and running without a browser are the reasons to use this today, not raw speed.

## Development

```sh
blood check
blood test
```

| Path | Contents |
|---|---|
| `model.blood` | The animation model and the JSON parser |
| `eval.blood` | Keyframes, easing and transforms |
| `geom.blood` | Contours, trimming and dashes |
| `picture.blood` | Image loading, scaling and sampling |
| `render.blood` | Layers, masks, mattes and painting |
| `main.blood` | The command line |
| `web/` | WebAssembly exports, JavaScript player and demo |
| `tools/` | Web build, sample generators and image comparison |

To repeat the accuracy check, draw reference frames with `tools/reference.py`, which needs Chromium and lottie-web, then compare them:

```sh
export CHROME=/path/to/chromium LOTTIE_JS=/path/to/lottie_svg.min.js
tools/reference.py samples/gatin.json ref/out/gatin 0,30,60
tools/check.sh "$PWD/ref"
```

`tools/check.sh` needs Python with NumPy and Pillow, and writes side-by-side sheets next to the results.

Bug reports are most useful with the Lottie file attached and the frame number that looks wrong.

## License

[MIT](LICENSE). Four of the samples come from [lottie-web](https://github.com/airbnb/lottie-web) and are covered by [its license](samples/LICENSE.md).
