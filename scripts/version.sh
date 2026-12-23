#!/usr/bin/env bash
# Print the bloodpints version, failing if the files that state it disagree.
set -euo pipefail
pkg="$(cd "$(dirname "$0")/.." && pwd)"
version="$(sed -n 's/^priv const BLOODPINTS_VERSION: str = "\(.*\)"$/\1/p' "$pkg/main.blood")"
[ -n "$version" ] || { echo "version.sh: no BLOODPINTS_VERSION in main.blood" >&2; exit 1; }
grep -qx "    version: \"$version\"" "$pkg/package.blood" ||
    { echo "version.sh: package.blood does not say $version" >&2; exit 1; }
grep -qxF "{% set version = \"$version\" %}" "$pkg/recipe/meta.yaml" ||
    { echo "version.sh: recipe/meta.yaml does not say $version" >&2; exit 1; }
echo "$version"
