#!/usr/bin/env bash
# Builds the demo player and publishes it to the gh-pages branch, as the repository's own git user.
set -euo pipefail
cd "$(dirname "$0")/.."
name=$(git config user.name); email=$(git config user.email); url=$(git remote get-url origin)
from=$(git rev-parse --short HEAD)
[ -z "$(git status --porcelain)" ] || { echo "commit your changes first" >&2; exit 1; }
tools/build_web.sh
site=$(mktemp -d); trap 'rm -rf "$site"' EXIT
git clone -q --depth 1 --branch gh-pages "$url" "$site" 2>/dev/null || { git init -q -b gh-pages "$site"; git -C "$site" remote add origin "$url"; }
cp build/player.html "$site/index.html"; touch "$site/.nojekyll"
cd "$site"; git add -A
if git diff --cached --quiet; then echo "demo is already up to date"; exit 0; fi
git -c user.name="$name" -c user.email="$email" commit -q -m "Publish demo from $from"
git push -q origin gh-pages
