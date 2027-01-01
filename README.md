<div align="center">

# Lottie Blood

**Render Lottie animations to video, or play them in the browser, with one small engine written in [Blood](https://blood-lang.org).**

[![License: MIT](https://img.shields.io/badge/license-MIT-a3142a)](LICENSE)
![Blood 0.0.26](https://img.shields.io/badge/blood-0.0.26-5e0818)
[![Release](https://img.shields.io/github/v/release/mangerik/lottie-blood?color=e8590c)](https://github.com/mangerik/lottie-blood/releases/latest)
![Status: prototype](https://img.shields.io/badge/status-prototype-ffd23f)

<img src="docs/preview.gif" alt="A title that turns from HAPPY into 2027, rendered from a Lottie file by Lottie Blood" width="720">

**[Try the live demo](https://mangerik.github.io/lottie-blood/)**

</div>

Lottie Blood reads [Lottie](https://lottie.github.io) (Bodymovin) JSON and draws every frame itself, on the CPU. The command line tool needs no browser. The same code compiles to a WebAssembly module for the web.

- **Video from the command line.** MP4, GIF, WebM with transparency, or single PNG frames.
- **Video templates.** Swap text, pictures and colors, and make one video per row of a CSV file.
- **Small on the web.** The module is about 355 KB gzipped and imports nothing.
- **Checked against lottie-web.** Frames are compared with the reference player, pixel by pixel.
- **Safe with unknown files.** Every frame has a fixed work budget, far above what normal files need, so a broken or hostile file cannot hang the renderer while it draws.
- **Honest about gaps.** The tool lists features a file uses that it cannot draw yet.

> [!NOTE]
> This is an early prototype, and Blood itself is pre-alpha. Expect breaking changes. See [what is supported](#feature-support) before relying on it.

## Contents

[Getting started](#getting-started) · [Command line](#command-line) · [Templates](#templates) · [Browser](#browser) · [Feature support](#feature-support) · [Accuracy](#accuracy) · [Speed](#speed) · [Development](#development) · [License](#license)

## Getting started

### Download

| System | File | Needs |
|---|---|---|
| Linux, x86-64 | [lottie-blood-0.3.0-linux-x86_64.tar.gz](https://github.com/mangerik/lottie-blood/releases/download/v0.3.0/lottie-blood-0.3.0-linux-x86_64.tar.gz) | glibc 2.34 or newer, as in Ubuntu 22.04 and Debian 12 |
| macOS, Apple Silicon | [lottie-blood-0.3.0-macos-arm64.tar.gz](https://github.com/mangerik/lottie-blood/releases/download/v0.3.0/lottie-blood-0.3.0-macos-arm64.tar.gz) | macOS 15 or newer |
| Windows, x86-64 | [lottie-blood-0.3.0-windows-x86_64.zip](https://github.com/mangerik/lottie-blood/releases/download/v0.3.0/lottie-blood-0.3.0-windows-x86_64.zip) | Windows 10 or newer |
| Browser | [lottie-blood-0.3.0-web.tar.gz](https://github.com/mangerik/lottie-blood/releases/download/v0.3.0/lottie-blood-0.3.0-web.tar.gz) | See [Browser](#browser) |

On Linux, and on macOS with `macos-arm64` in place of `linux-x86_64`:

```sh
curl -LO https://github.com/mangerik/lottie-blood/releases/download/v0.3.0/lottie-blood-0.3.0-linux-x86_64.tar.gz
tar xzf lottie-blood-0.3.0-linux-x86_64.tar.gz
./lottie-blood-0.3.0-linux-x86_64/lottie --version
```

On Windows, in PowerShell:

```powershell
curl.exe -LO https://github.com/mangerik/lottie-blood/releases/download/v0.3.0/lottie-blood-0.3.0-windows-x86_64.zip
Expand-Archive lottie-blood-0.3.0-windows-x86_64.zip .
.\lottie-blood-0.3.0-windows-x86_64\lottie.exe --version
```

Writing video files also needs [FFmpeg](https://ffmpeg.org) in the `PATH`. The x86-64 programs need a processor with AVX2, which most have had since about 2013.

The programs are not signed, so a copy downloaded with a browser may be stopped at first. `SHA256SUMS` in the [release](https://github.com/mangerik/lottie-blood/releases/latest) has the checksums to compare with. Then, on macOS, run `xattr -d com.apple.quarantine lottie` in the program's folder. On Windows, choose **More info** and **Run anyway**.

### Build from source

You need:

- [Blood](https://blood-lang.org) 0.0.26
- Clang 16 or newer, and LLD (`sudo apt install clang lld` on Debian and Ubuntu)

```sh
git clone https://github.com/mangerik/lottie-blood
cd lottie-blood
mkdir -p build
blood build lottie.main --release -o build/lottie
./build/lottie render samples/adrock.json adrock.mp4
```

Every change is built and tested on Linux (x86-64), macOS 15 (Apple Silicon) and Windows Server 2025 (x86-64), and draws the same pictures on all three.

- **macOS:** Apple's command line tools have the compiler: `xcode-select --install`. Macs with Intel processors are not supported, as Blood has no compiler for them.
- **Windows:** install what the [Blood guide for Windows](https://github.com/anomalyco/blood/blob/v0.0.26/docs/windows-bootstrap.md) lists, then run `tools/build_windows.ps1` in place of the last two commands. It makes `build/lottie.exe`, which needs no other DLLs.

On x86-64 the result needs a processor with AVX2, like the download does. For an older one, set `BLOOD_CPU=generic` when you build.

## Command line

| Command | What it does |
|---|---|
| `lottie info FILE.json` | Prints size, frame rate and length, and any unsupported features |
| `lottie frame FILE.json N OUT.png` | Saves frame `N`, counted from 0, with transparency |
| `lottie render FILE.json OUT` | Writes the whole animation as `.mp4`, `.webm` or `.gif` |
| `lottie fields FILE.json` | Lists the text, pictures and colors that can be replaced |
| `lottie batch FILE.json DATA OUT` | Writes one video per row of a `.csv` or `.json` file |
| `lottie --version` | Prints the version |

| Option | What it does |
|---|---|
| `--set NAME=VALUE` | Replaces the text, picture or color of the layer called `NAME` |
| `--font NAME=FILE` | Uses a font file for the font called `NAME` in the animation |

WebM keeps transparency. MP4 and GIF are drawn on white. MP4 and WebM carry the animation's sound, and GIF is silent.

Images and sounds can be inside the JSON or beside it. Files are only read from the animation's own folder and the folders in it.

Text is drawn from the letter shapes in the JSON when the file has them. Otherwise it needs a TrueType or OpenType font, from `--font` or, failing that, the closest one installed on the system. Results can therefore differ a little between computers that have different fonts. A variable font is drawn at the weight, width and slant that the animation asks for. Text drawn from a font file uses the font's own kerning, and joins letters such as `fi` when they are not spaced or animated one by one. lottie-web does neither, so such text can be slightly narrower here.

## Templates

Any layer with a name can be filled in. `fields` shows what a file offers:

```console
$ lottie fields samples/promo.json
text	Price	Rp 0
color	Accent	#cc401f
text	Tagline	Tagline
text	Product	Product name
image	Photo	
color	Paper	#fffaf2
```

Set values one at a time:

```sh
lottie render samples/promo.json lamp.mp4 --set "Product=Desk lamp" --set "Accent=#0d5c63"
```

Or give a table whose columns are named after the layers. `{Product}` in the output name takes the value from that column, and `{#}` is the row number:

```sh
lottie batch samples/promo.json samples/promo/products.csv "{#}-{Product}.mp4"
```

Text that is too long shrinks to fit.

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
await player.loadSounds(new URL("animations/", document.baseURI));   // only needed when it has sound
player.play();
```

| Member | Purpose |
|---|---|
| `play()`, `pause()` | Control playback |
| `seek(frame)` | Go to a frame, which may be fractional |
| `resize(width, height)` | Redraw at a new pixel size, so shapes stay sharp |
| `loadImages(base)` | Load images inside the file and, given a `base` URL, ones beside it. Resolves to the ids that failed |
| `setImage(id, blob)` | Supply one image yourself |
| `loadSounds(base)`, `setSound(id, blob)` | The same for sounds |
| `volume`, `muted`, `hasSound` | Loudness from 0 to 1, silence, and whether the animation plays any sound |
| `set(name, value)` | Replace the text or color of a layer |
| `setFont(name, bytes)` | Supply a TrueType or OpenType font |
| `speed`, `loop` | Playback rate, and whether to repeat |
| `info` | Size, frame rate, frame count, warnings, replaceable fields, and the images, sounds and fonts still to load |
| `close()` | Free the animation's memory |

The player is an `EventTarget` that sends `frame` and `state` events.

Browsers only allow sound after a click or key press. Until then the animation plays silently.

## Feature support

| Area | Supported | Not yet |
|---|---|---|
| **Layers** | Shape, solid, null, precomp, text, camera, image (PNG, JPEG, WebP), audio (MP3, WAV, Ogg, Opus, FLAC, AAC) | |
| **Text** | Embedded letters, TrueType and OpenType fonts with kerning and standard ligatures, text boxes, text on a path, tracking, animators with range and [expression](#expressions) selectors, letters that turn in 3D, blur or change hue, variable TrueType fonts | Variable fonts with CFF2 outlines |
| **Shapes** | Path, rectangle, ellipse, star, polygon, group, repeater, rounded corners, merge paths, pucker & bloat, zig zag, twist, offset path | Wiggle paths |
| **Paint** | Fill, stroke, dashes, linear and radial gradients with highlight | |
| **Animation** | Easing, hold, motion paths, trim paths, parenting, time remapping, auto-orient, [expressions](#expressions) | |
| **Compositing** | Opacity, alpha and luma mattes, masks in every mode, with expansion and feather | |
| **Blend modes** | All 16 in the format | |
| **Effects** | Gaussian blur, drop shadow, fill, tint, tritone, stroke, levels, set matte (alpha), transform, radial wipe | Others |
| **3D** | Layers, rotation, orientation, parenting, cameras, depth order, layers that cut through each other, also across collapsed precomps | Lights, which the After Effects exporter leaves out |

### Expressions

After Effects expressions run in a small JavaScript interpreter that is part of the engine. They can reach nothing outside the animation.

| | Supported |
|---|---|
| **Language** | Variables, functions and arrows, loops, conditions, `switch`, `try`, template strings, and the usual `Math`, array and string methods |
| **Time** | `time`, `loopIn`, `loopOut`, `valueAtTime`, `velocityAtTime`, `key`, `nearestKey`, `posterizeTime`, `smooth` |
| **Text selectors** | `textIndex`, `textTotal`, `selectorValue` |
| **Links** | `thisComp.layer()`, `effect()`, `content()`, `mask()`, `parent`, `toComp`, `fromComp`, `sourceRectAtTime` |
| **Values** | `linear`, `ease`, `clamp`, `wiggle`, `random`, `noise`, `length`, `lookAt`, color conversion, `createPath`, `text.sourceText` |

An expression that fails, or runs for too long, leaves its property at the value it has without one, and `lottie info` says which layer it is on. `wiggle` and `random` give the same result on every run, but not the same numbers as After Effects. Regular expressions, classes and `Date` are not supported.

## Accuracy

<img src="docs/comparison.png" alt="The same 25 test cells drawn by Lottie Blood and by lottie-web" width="100%">

Three to ten frames of each sample are compared with lottie-web 5.12.2 in Chromium: with its HTML player for `space`, which has a camera, and with its SVG player for the rest. SSIM is 1 when two images are identical.

| Sample | Size | Lowest SSIM |
|---|---|---|
| `gatin` | 800×800 | 0.9997 |
| `adrock` | 690×913 | 0.9995 |
| `images` | 600×600 | 0.9991 |
| `text` | 600×600 | 0.9991 |
| `textpath` | 600×600 | 0.9991 |
| `bodymovin` | 1820×275 | 0.9983 |
| `effects` | 600×600 | 0.9978 |
| `space` | 640×480 | 0.9975 |
| `expressions` | 600×600 | 0.9973 |
| `happy2027` | 1920×1080 | 0.9928 |

The picture above shows `features.json`, with one cell per feature. 23 of its 25 cells match. The other two are places where lottie-web itself is off:

- **First cell of the fourth row:** an inverted mask, which lottie-web only applies right of and below the layer's origin.
- **Last cell:** a repeater with a negative offset, where lottie-web draws two of the three copies on top of each other.

**Merge paths** are why `happy2027` scores lowest: lottie-web leaves them out, so the dots in its digits spill over the outline instead of staying inside. Lottie Blood follows the file, and its merging is tested on random pairs of shapes instead. `shapes.json` shows every mode, along with auto-orient, mask expansion and mask feather, which lottie-web leaves out too.

**Crossing 3D layers** are in `crossing.json`. Each pixel stacks them by depth, so there is no seam where they meet. As files of their own, its four scenes match lottie-web's HTML player with a lowest SSIM of 0.9844. Inside precomps, as in the sample, that player puts what the camera sees in the wrong place.

**Collapsed precomps** are in `nested.json`. When a file marks a precomp with After Effects' *collapse transformations*, its layers share the camera, depth order and crossings of the composition around it, and are not cut off at its edges. Frames are identical to those of a file with the same layers written flat. lottie-web ignores the mark: its HTML player always shares the space, with a lowest SSIM of 0.9968, and its SVG player always cuts the layers off. A precomp with a mask, matte, effect or blend mode is drawn as a whole.

**Gradient highlights** match lottie-web with a lowest SSIM of 0.9988. The mask modes lighten, darken and difference, which it draws as plain adding, are tested by calculation instead. Both are in `paint.json`.

**Letters in 3D** are in `letters.json`. On a 3D layer every letter turns in space by itself, as in After Effects, while lottie-web flattens them onto their layer. Compared with a file that has one 3D layer per letter, the lowest SSIM is 0.9957. Letter blur, checked the same way, gives 0.9992.

**Path modifiers** are in `modifiers.json`. Pucker & bloat, zig zag and offset path match lottie-web, with a lowest SSIM of 0.9986. lottie-web has no twist, so that one follows how After Effects draws it: close for a single path, but not checked for several paths under one twist.

**Stroke, levels, set matte and transform** are in `reveal.json`. They match lottie-web, with a lowest SSIM of 0.9975. Effects apply in the order of the file, as in After Effects, while lottie-web always draws strokes first and moves the layer last. lottie-web has no radial wipe, so that one follows After Effects and is not checked against a reference.

**Audio** is in `audio.json`. The mix matches one worked out separately for trimmed, stretched, remapped, nested and fading sounds, to the sample and within 0.3 dB. In Chromium, sound and picture stay within a few milliseconds of each other while playing, and settle in the first moments after a start or a jump. Sound that is stretched changes its pitch. The After Effects exporter can write volumes in decibels, which lottie-web reads as percent, so a sound at its normal level is silent there. Lottie Blood plays such files when it can tell: when a volume has two channels and goes below 0, or never above it.

Other known differences: `valueAtTime` on another layer includes that layer's expression, as in After Effects, while lottie-web leaves it out. A mask that expands gets round corners here and square ones there. And lottie-web turns 3D orientations at an even speed, while Lottie Blood follows the easing in the file.

## Speed

Measured on a laptop with an 8-thread Intel Tiger Lake processor. Browser times are the best of three runs.

| Sample | Frames | To MP4, with encoding | In the browser, per frame |
|---|---|---|---|
| `gatin` | 80 | 0.5 s | 5.5 ms |
| `bodymovin` | 103 | 0.8 s | 4.8 ms |
| `happy2027` | 99 | 1.6 s | 10.6 ms |
| `adrock` | 392 | 1.9 s | 2.6 ms |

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
| `geom.blood`, `modify.blood`, `merge.blood` | Contours, trimming and dashes, path modifiers, and merge paths |
| `space.blood`, `depth.blood` | 3D layers, cameras and depth order, and layers that cross |
| `nest.blood` | Collapsed precomps |
| `text.blood`, `font.blood`, `variable.blood`, `letters.blood`, `cff.blood`, `kerning.blood` | Text layout and animators, and the font reader |
| `script.blood`, `expression.blood`, `host.blood` | The expression parser, its interpreter, and what scripts can see and call |
| `sound.blood`, `mixer.blood` | When each sound plays, and decoding and mixing them for videos |
| `effects.blood`, `reveal.blood` | Blend modes and layer effects |
| `template.blood` | Replacing text, pictures and colors |
| `picture.blood` | Image loading, scaling and sampling |
| `render.blood` | Layers, masks, mattes and painting |
| `shelf.blood`, `system.blood` | Installed fonts on Windows and macOS, paths, and starting FFmpeg |
| `budget.blood` | How much work one frame may take |
| `main.blood` | The command line |
| `web/` | WebAssembly exports, JavaScript player and demo |
| `tools/` | Web and Windows builds, a test of the whole program, sample generators and image comparison |

To repeat the accuracy check, draw reference frames with `tools/reference.py`, which needs Chromium and lottie-web, then compare them:

```sh
export CHROME=/path/to/chromium LOTTIE_JS=/path/to/lottie_svg.min.js
export LOTTIE_HTML_JS=/path/to/lottie_html.min.js   # for files with a camera
tools/reference.py samples/gatin.json ref/out/gatin 0,30,60
tools/check.sh "$PWD/ref"
```

`tools/check.sh` needs Python with NumPy and Pillow, and writes side-by-side sheets next to the results.

`python3 tools/smoke.py build/lottie OUT` uses the built program the way people do. `tools/release.sh` packs a release. Changes are listed in the [changelog](CHANGELOG.md), and plans in the [roadmap](ROADMAP.md).

Bug reports are most useful with the Lottie file attached and the frame number that looks wrong.

## License

[MIT](LICENSE). Four of the samples come from [lottie-web](https://github.com/airbnb/lottie-web) and are covered by [its license](samples/LICENSE.md).
