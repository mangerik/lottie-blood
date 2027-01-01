#!/usr/bin/env bash
# Packs a release into build/release, ready to upload. Before it, build build/lottie and build/lottie.wasm,
# and put the programs that the Build workflow made for this commit in build/ports:
#   gh run download RUN --dir build/ports --pattern 'lottie-*'
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(sed -n 's/.*version: "\(.*\)".*/\1/p' package.blood)
[ "$(build/lottie --version)" = "lottie $version" ] || { echo "build/lottie is not version $version"; exit 1; }
grep -q "^## $version " CHANGELOG.md || { echo "CHANGELOG.md has no entry for $version"; exit 1; }
mac=build/ports/lottie-macos-arm64/lottie
windows=build/ports/lottie-windows-x86_64/lottie.exe
for f in "$mac" "$windows"; do grep -aqF "$version" "$f" || { echo "$f is missing or not version $version"; exit 1; }; done
chmod +x "$mac"
blood=$(dirname "$(readlink -f "$(command -v blood)")")
out=build/release

# pack NAME FILE...: an archive with these files, and the licenses of all code inside them
pack() {
    local dir=$out/$1; shift
    mkdir -p "$dir/licenses"
    cp "$@" LICENSE CHANGELOG.md "$dir/"
    cp "$blood/LICENSE" "$dir/licenses/blood.txt"
    cp "$blood/THIRD-PARTY-NOTICES.md" "$blood/UNICODE-LICENSE.txt" "$dir/licenses/"
    case $dir in
        *windows*) (cd "$out" && python3 -m zipfile -c "$(basename "$dir").zip" "$(basename "$dir")") ;;
        *) tar -C "$out" --sort=name --owner=0 --group=0 --numeric-owner -czf "$dir.tar.gz" "$(basename "$dir")" ;;
    esac
}
pack "lottie-blood-$version-linux-x86_64" build/lottie README.md
pack "lottie-blood-$version-macos-arm64" "$mac" README.md
pack "lottie-blood-$version-windows-x86_64" "$windows" README.md
pack "lottie-blood-$version-web" build/lottie.wasm web/player.js
cd "$out"
sha256sum "lottie-blood-$version-"*.tar.gz "lottie-blood-$version-"*.zip | tee SHA256SUMS
