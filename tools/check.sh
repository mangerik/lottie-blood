#!/usr/bin/env bash
# check.sh REF_ROOT: compares sample frames with reference PNGs in REF_ROOT/out/NAME/FRAME.png.
set -u
cd "$(dirname "$0")/.."; R=$1
for d in "$R"/out/*/; do n=$(basename "$d"); (
    mkdir -p "$R/ours/$n"
    { ./build/lottie info "samples/$n.json"
      for p in "$d"*.png; do f=$(basename "$p" .png); ./build/lottie frame "samples/$n.json" "$f" "$R/ours/$n/$f.png" 2>/dev/null; done
      python3 tools/compare.py "$R/ours/$n" "$d" "$R/$n-sheet.png"; } > "$R/ours/$n.txt" 2>&1
) & done; wait
for f in "$R"/ours/*.txt; do echo "== $(basename "$f" .txt)"; cat "$f"; done
