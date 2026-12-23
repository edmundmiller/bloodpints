#!/usr/bin/env bash
# Download the pinned Blood release, verify it, and unpack it into <dir>.
# Usage: install_blood.sh <dir>     (then put <dir> on PATH)
set -euo pipefail
[ $# -eq 1 ] || { sed -n '2,3p' "$0" >&2; exit 2; }
. "$(dirname "$0")/sha256.sh"
version=0.0.19
case "$(uname -s)-$(uname -m)" in
Linux-x86_64) platform=linux-x86_64 sha=1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8 ;;
Linux-aarch64) platform=linux-arm64 sha=248d179c4d42c238a05ab8508b5de2c9ee32782290532274e8056393e46d1e90 ;;
Darwin-arm64) platform=macos-arm64 sha=7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128 ;;
*) echo "install_blood.sh: no Blood release for $(uname -s)-$(uname -m)" >&2; exit 1 ;;
esac
archive="$(mktemp)"
trap 'rm -f "$archive"' EXIT
curl -fsSL --retry 3 -o "$archive" \
    "https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-$platform.tar.gz"
got="$(sha256_of "$archive")"
[ "$got" = "$sha" ] || { echo "install_blood.sh: sha256 $got, expected $sha" >&2; exit 1; }
mkdir -p "$1"
tar -xzf "$archive" -C "$1"
"$1/blood" --version
