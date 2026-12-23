#!/usr/bin/env bash
# Pack build/bin/bloodpints (from ci.sh) into dist/ with the pints_caller symlink.
# Usage: package_release.sh <platform>     e.g. linux-x86_64
set -euo pipefail
[ $# -eq 1 ] || { sed -n '2,3p' "$0" >&2; exit 2; }
cd "$(dirname "$0")/.."
name="bloodpints-$(scripts/version.sh)-$1"
stage="build/stage/$name"
rm -rf "$stage"
mkdir -p "$stage/bin" dist
cp build/bin/bloodpints "$stage/bin/"
ln -s bloodpints "$stage/bin/pints_caller"
cp LICENSE THIRD-PARTY-NOTICES.md README.md "$stage/"
tar -czf "dist/$name.tar.gz" -C build/stage "$name"
echo "dist/$name.tar.gz"
