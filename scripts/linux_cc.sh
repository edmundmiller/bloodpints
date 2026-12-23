#!/bin/sh
# BLOOD_CC for Linux. Blood 0.0.19 links only libm, but before glibc 2.34 the
# pthread and dlsym symbols its runtime uses live in libpthread and libdl, so
# add both when linking. Compile steps pass through untouched.
#   BLOOD_CLANG=path   the clang to run (default: clang)
for arg in "$@"; do
    case "$arg" in
    -c | -E | -S | --version) exec "${BLOOD_CLANG:-clang}" "$@" ;;
    esac
done
exec "${BLOOD_CLANG:-clang}" "$@" -lpthread -ldl
