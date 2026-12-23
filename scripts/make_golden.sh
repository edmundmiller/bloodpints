#!/usr/bin/env bash
# Regenerate golden/ from the pinned oracle container. Needs docker and the
# fetch_fixtures.sh BAMs under $NASCENT_BLOOD. Usage: make_golden.sh [case-name-substring]
set -euo pipefail
pkg="$(cd "$(dirname "$0")/.." && pwd)"
data="${NASCENT_BLOOD:-$HOME/data/nascent-blood}"
image=community.wave.seqera.io/library/pybedtools_bedtools_htslib_pip_pypints@sha256:3862ae288b6a0ed4ae59ad6b63c7f12c2586efcf7a3ce67f82d499ba47eb6562
run() {
    docker run --rm --platform linux/amd64 -u "$(id -u):$(id -g)" -e PYTHONDONTWRITEBYTECODE=1 \
        -e MPLCONFIGDIR=/tmp -v "$pkg/golden:/golden" -v "$pkg/scripts:/scripts:ro" \
        -v "$data/fixtures/bams/pints:/fixtures:ro" "$image" "$@"
}
mkdir -p "$pkg/golden/inputs"
if [ $# -eq 0 ]; then
    run python /scripts/make_inputs.py /golden/inputs /fixtures
fi
run python /scripts/make_golden.py /golden /fixtures "${1:-}"
