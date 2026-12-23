#!/usr/bin/env bash
# Cross-build the Linux x86-64 binary from macOS arm64.
# Usage: build_linux.sh <output-path> [extra blood build args]
#
# `blood build --target x86_64-unknown-linux-gnu` compiles with the host clang
# but Apple's ld cannot link ELF, so BLOOD_CC points at a shim that runs only the
# link step with gcc in a linux/amd64 container. On a Linux x86-64 host plain
# `blood build bloodpints.main --release` does the job.
#
# The binary needs x86-64-v3 (AVX2). BLOOD_CPU=generic builds one without it,
# which also runs under Rosetta.
set -euo pipefail
[ $# -ge 1 ] || { sed -n '2,3p' "$0" >&2; exit 2; }
pkg="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$(dirname "$1")"
out="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
shift
shim="$(mktemp -d)"
trap 'rm -rf "$shim"' EXIT
cat >"$shim/cc" <<'SHIM'
#!/usr/bin/env bash
link=1
for a in "$@"; do
    case "$a" in -c | --version | -E | -S) link=0 ;; esac
done
if [ "$link" = 0 ]; then exec clang "$@"; fi
args=()
for a in "$@"; do
    case "$a" in --target=*) ;; *) args+=("$a") ;; esac
done
exec docker run --rm --platform linux/amd64 -v "$PWD:$PWD" -v "$LINK_OUTDIR:$LINK_OUTDIR" -w "$PWD" \
    "${LINK_IMAGE:-gcc:14}" gcc "${args[@]}"
SHIM
chmod +x "$shim/cc"
cd "$pkg"
LINK_OUTDIR="$(dirname "$out")" BLOOD_CC="$shim/cc" \
    blood build bloodpints.main --release --target x86_64-unknown-linux-gnu -o "$out" "$@"
