#!/usr/bin/env bash
# Everything CI checks, runnable locally: tests, type check, lint, release build
# and docker-free parity on every golden. Needs the pinned blood on PATH.
# Leaves the binary at build/bin/bloodpints.
set -euo pipefail
cd "$(dirname "$0")/.."
test_args=()
if [ "$(uname -s)" = Linux ]; then
    # Both work around Blood 0.0.19: see repro/linux-blood-0.0.19.md.
    export BLOOD_CC="${BLOOD_CC:-$PWD/scripts/linux_cc.sh}"
    test_args=(--engine vm)
fi
# Release binaries must run on any CPU of the architecture.
[ "$(uname -m)" != x86_64 ] || export BLOOD_CPU="${BLOOD_CPU:-generic}"

version="$(scripts/version.sh)"
# Blood refuses a package directory with a symlink in it; drop an earlier run's.
rm -rf build/bin build/stage
blood --version
blood test ${test_args[@]+"${test_args[@]}"}
blood check
blood lint
mkdir -p build/bin
blood build bloodpints.main --release -o build/bin/bloodpints

ln -sf bloodpints build/bin/pints_caller
[ "$(build/bin/bloodpints --version)" = "$version" ]
[ "$(build/bin/bloodpints --upstream-version)" = 1.1.13 ]
[ "$(build/bin/pints_caller --version)" = 1.1.13 ]

scripts/fetch_fixtures.sh build/nascent-blood
REQUIRE_ALL=1 NASCENT_BLOOD="$PWD/build/nascent-blood" BLOODPINTS="$PWD/build/bin/bloodpints" \
    scripts/parity.sh
