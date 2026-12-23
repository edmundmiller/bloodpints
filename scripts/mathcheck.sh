#!/usr/bin/env bash
# Differential test of the glibc/scipy/pandas ports against the oracle container.
# Usage: bloodpints/scripts/mathcheck.sh [samples-per-function]
set -euo pipefail
pkg="$(cd "$(dirname "$0")/.." && pwd)"
image=community.wave.seqera.io/library/pybedtools_bedtools_htslib_pip_pypints:39699b96998ec5f6
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
(cd "$pkg" && blood build bloodpints.main --release -o "$work/mathcheck")
python3 "$pkg/scripts/mathcheck.py" gen "${1:-20000}" >"$work/in.txt"
"$work/mathcheck" __mathcheck <"$work/in.txt" >"$work/blood.txt"
docker run -i --rm --platform linux/amd64 -v "$pkg/scripts:/s:ro" "$image" \
    python /s/mathcheck.py oracle <"$work/in.txt" >"$work/oracle.txt"
paste -d'\t' "$work/in.txt" "$work/oracle.txt" "$work/blood.txt" | awk -F'\t' '
    { split($1, a, " "); n[a[1]]++; if ($2 != $3) { bad[a[1]]++; if (bad[a[1]] <= 3) print "  diff " $1 " oracle=" $2 " blood=" $3 } }
    END { fail = 0; for (f in n) { printf "%s %s: %d/%d differ\n", bad[f] ? "FAIL" : "PASS", f, bad[f], n[f]; if (bad[f]) fail = 1 } exit fail }'
