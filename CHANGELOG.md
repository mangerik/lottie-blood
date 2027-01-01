# Changelog

## 0.3.0 (2027-01-01)

Programs for Windows and macOS.

### Added

- **Windows and macOS:** ready-made programs for Windows (x86-64) and macOS (Apple Silicon), which draw the same pictures as on Linux.
- **Installed fonts:** they are found without fontconfig, and the right font of a collection (`.ttc`) is used.

### Changed

- FFmpeg is only started from the folders in `PATH`, never from the folder one works in.

### Known gaps

- The programs are not signed, so Windows and macOS may warn before the first start.
- The Windows program has been tested on Windows Server 2022 and 2025, not on Windows 10 or 11.
- There is no program for Macs with Intel processors.
- Sound after the first ten minutes is left out, with a warning.
- Stretched sound changes its pitch.
- Browser sound has only been tested in Chromium.
- Lights, which the After Effects exporter leaves out, wiggle paths and other effects.
- Variable fonts with CFF2 outlines.
- Set matte uses only the alpha of the other layer.
- Reading a very large file can take several gigabytes of memory. The work limit covers drawing, not reading.
- Results are compared with lottie-web, not with After Effects.

## 0.2.0 (2027-01-01)

Sound, and 3D that reaches across precomps.

### Added

- **Audio in videos:** MP4 and WebM carry the animation's sound, also in batches. GIF stays silent.
- **Audio in the browser:** the player keeps sound in step with the picture, with `loadSounds`, `setSound`, `volume`, `muted` and `hasSound`.
- **Formats:** MP3, WAV, Ogg, Opus, FLAC and AAC, inside the JSON or beside it.
- **Timing and volume:** trimmed, stretched, time-remapped and nested sounds, and animated volume, in percent or decibels.
- **Collapsed precomps:** their layers share the camera, depth order and crossings of the composition around them.

### Known gaps

- Sound after the first ten minutes is left out, with a warning.
- Stretched sound changes its pitch.
- Browser sound has only been tested in Chromium.
- Lights, which the After Effects exporter leaves out, wiggle paths and other effects.
- Variable fonts with CFF2 outlines.
- Set matte uses only the alpha of the other layer.
- Reading a very large file can take several gigabytes of memory. The work limit covers drawing, not reading.
- Results are compared with lottie-web, not with After Effects.

## 0.1.0 (2026-12-31)

The first release. It is an early prototype: expect breaking changes.

### Command line

- Render a Lottie file to MP4, GIF or WebM with transparency, or save single PNG frames.
- Fill in templates: replace text, pictures and colors, and make one video per row of a CSV or JSON file.
- `lottie info` lists the features a file uses that cannot be drawn yet.

### Browser

- The same engine as a WebAssembly module that imports nothing, with a small JavaScript player.

### What it draws

- **Layers:** shapes, solids, images, text, precomps, nulls and cameras.
- **Shapes:** all basic shapes, gradients with highlights, dashes, trim paths, repeaters, rounded corners, merge paths, pucker & bloat, zig zag, twist and offset path.
- **Text:** TrueType, OpenType and variable TrueType fonts, kerning, standard ligatures, text boxes, text on a path, and animators that move, turn in 3D, blur or recolor each letter.
- **Compositing:** mattes, masks in every mode with expansion and feather, and all 16 blend modes.
- **Effects:** Gaussian blur, drop shadow, fill, tint, tritone, stroke, levels, set matte, transform and radial wipe.
- **3D:** layers and cameras, depth order, and layers that cut through each other.
- **Expressions:** a built-in interpreter for the After Effects expression language, without regular expressions, classes and `Date`.

### Known gaps

- Audio, lights, wiggle paths and other effects.
- Variable fonts with CFF2 outlines.
- 3D layers inside a precomp do not mix with 3D layers outside it.
- Set matte uses only the alpha of the other layer.
- Reading a very large file can take several gigabytes of memory. The work limit covers drawing, not reading.
- Results are compared with lottie-web, not with After Effects.
