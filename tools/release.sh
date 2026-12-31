#!/usr/bin/env bash
# Packs build/lottie and build/lottie.wasm into build/release, ready to upload. Build both first.
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(sed -n 's/.*version: "\(.*\)".*/\1/p' package.blood)
[ "$(build/lottie --version)" = "lottie $version" ] || { echo "build/lottie is not version $version"; exit 1; }
grep -q "^## $version " CHANGELOG.md || { echo "CHANGELOG.md has no entry for $version"; exit 1; }
blood=$(dirname "$(readlink -f "$(command -v blood)")")
out=build/release

# pack NAME FILE...: an archive with these files, and the licenses of all code inside them
pack() {
    local dir=$out/$1; shift
    mkdir -p "$dir/licenses"
    cp "$@" LICENSE CHANGELOG.md "$dir/"
    cp "$blood/LICENSE" "$dir/licenses/blood.txt"
    cp "$blood/THIRD-PARTY-NOTICES.md" "$blood/UNICODE-LICENSE.txt" "$dir/licenses/"
    tar -C "$out" --sort=name --owner=0 --group=0 --numeric-owner -czf "$dir.tar.gz" "$(basename "$dir")"
}
pack "lottie-blood-$version-linux-x86_64" build/lottie README.md
pack "lottie-blood-$version-web" build/lottie.wasm web/player.js
cd "$out"
sha256sum "lottie-blood-$version-linux-x86_64.tar.gz" "lottie-blood-$version-web.tar.gz" | tee SHA256SUMS
