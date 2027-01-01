# Roadmap

What is planned, in rough order. What changed already is in the [changelog](CHANGELOG.md).

## Now: programs for Windows and macOS

- Ready-made programs for Windows (x86-64) and macOS (Apple Silicon), built and tested on each system.

## Next

1. **Less memory for large files.** Reading a very large file can take several gigabytes, because the whole JSON is kept as a tree while the animation is built from it. The work limit covers drawing, not reading.
2. **Missing features.**
   - Wiggle paths.
   - More effects, the most used first.
   - Variable fonts with CFF2 outlines.
   - Set matte with channels other than alpha.

## Later

- **Audio:** sounds longer than ten minutes, stretching without a change of pitch, and checks in Firefox and Safari.
- **Checks against After Effects:** results are compared with lottie-web so far. Twist, radial wipe, collapsed precomps and audio levels would gain most from real exports.
- **Speed:** expressions copy a layer each time they look one up.
- **Expressions:** regular expressions, classes and `Date`.
- **Other systems:** Linux on ARM, and Macs with Intel processors once Blood has a compiler for them.

## Not planned

- **Lights:** the After Effects exporter does not write them to the file.
