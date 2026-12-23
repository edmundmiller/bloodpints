#!/usr/bin/env bash
# Fetch the two parity inputs too large for git: the merged per-group BAMs that
# nf-core/nascent's PINTS_CALLER consumed on its chr21 test profile.
# Usage: fetch_fixtures.sh <dir>     (writes <dir>/fixtures/bams/pints/*.bam;
#                                     pass <dir> to parity.sh as NASCENT_BLOOD)
#   FIXTURE_URL=url  where to fetch from (default: this repository's release
#                    assets; file:// works)
set -euo pipefail
[ $# -eq 1 ] || { sed -n '2,7p' "$0" >&2; exit 2; }
. "$(dirname "$0")/sha256.sh"
url="${FIXTURE_URL:-https://github.com/edmundmiller/bloodpints/releases/download/fixtures-v1}"
dest="$1/fixtures/bams/pints"
mkdir -p "$dest"
while read -r sha name; do
    if [ ! -f "$dest/$name" ] || [ "$(sha256_of "$dest/$name")" != "$sha" ]; then
        curl -fsSL --retry 3 -o "$dest/$name.part" "$url/$name"
        got="$(sha256_of "$dest/$name.part")"
        [ "$got" = "$sha" ] || { echo "fetch_fixtures.sh: $name sha256 $got, expected $sha" >&2; exit 1; }
        mv "$dest/$name.part" "$dest/$name"
    fi
    echo "ok $name"
done <<'LIST'
a838170f37145896acd547e9cfc3b8e05adbb3cb3495ae4730af5f09d7e1148d cd4.bam
05d39fcb8584c3742706228f1323a75827f13f0a4f77fa67c8c14b715cee8036 jurkat.bam
LIST
