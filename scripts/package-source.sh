#!/usr/bin/env bash
# Build dist/bloodpints-<version>-conda-src.tar.gz, the source archive of the
# bioconda recipe: the committed HEAD plus, per conda platform, the LLVM IR
# Blood emits for it. bioconda's Linux images are too old to run Blood (glibc
# 2.17, Blood needs 2.27), so the recipe compiles that IR with conda's clang.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/head" "$repo/dist"
git -C "$repo" archive HEAD | tar -x -C "$stage/head"
name="bloodpints-$("$stage/head/scripts/version.sh")"
mv "$stage/head" "$stage/$name"
cd "$stage/$name"
# The IR must run on any CPU of the architecture.
export BLOOD_CPU=generic
for pair in linux-64:x86_64-unknown-linux-gnu linux-aarch64:aarch64-unknown-linux-gnu \
    osx-arm64:aarch64-apple-darwin; do
    MACOSX_DEPLOYMENT_TARGET=11.0 blood build bloodpints.main --release \
        --target "${pair#*:}" --emit ir -o "$stage/$name/ir/${pair%:*}"
done
rm -rf .blood
COPYFILE_DISABLE=1 tar -czf "$repo/dist/$name-conda-src.tar.gz" -C "$stage" "$name"
echo "dist/$name-conda-src.tar.gz"
