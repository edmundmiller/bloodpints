#!/usr/bin/env bash
# Confirm the vendored files still equal the bloodqc commit they name.
set -euo pipefail
pkg="$(cd "$(dirname "$0")/.." && pwd)"
repo="${BLOODQC_REPO:-$HOME/src/seqera/bloodqc}"
status=0
for f in reader record aux bgzf tiles bam_pipeline; do
    file="$pkg/vendor/bloodqc/$f.blood"
    commit="$(sed -n '1s/.*@ //p' "$file")"
    if cmp -s <(tail -n +3 "$file") <(git -C "$repo" show "$commit:bloodqc/bam/$f.blood"); then
        echo "PASS $f.blood"
    else
        echo "FAIL $f.blood"
        status=1
    fi
done
exit $status
