#!/usr/bin/env bash
# Compare bloodpints with the oracle goldens under golden/. No docker needed.
#
# Usage: parity.sh [case-name-substring]
#   BLOODPINTS=/path/to/binary  use this build instead of building one
#   NASCENT_BLOOD=dir           fetch_fixtures.sh output, for the inputs too large to commit
#   THREADS=n                   override --thread in every case
#   KEEP=dir                    keep each case's outputs under dir/<case>
#   REQUIRE_ALL=1               fail if any case is skipped for a missing input
set -uo pipefail
pkg="$(cd "$(dirname "$0")/.." && pwd)"
golden="$pkg/golden"
data="${NASCENT_BLOOD:-$HOME/data/nascent-blood}"
. "$pkg/scripts/sha256.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

bin="${BLOODPINTS:-}"
if [ -z "$bin" ]; then
    (cd "$pkg" && blood build bloodpints.main --release -o "$tmp/bin/bloodpints") >/dev/null || exit 2
    bin="$tmp/bin/bloodpints"
fi
# Run it under the name nextflow uses.
mkdir -p "$tmp/path"
ln -s "$(cd "$(dirname "$bin")" && pwd)/$(basename "$bin")" "$tmp/path/pints_caller"

# The only differences allowed in logs: timestamps, the program's path on the
# "Command" line, and Python's traceback frames above an exception message.
mask() { # mask <timestamp-width>
    sed -E -e "s/^(PINTS - Caller - ).{$1}/\\1TS/" \
        -e 's#^(PINTS - Caller - TS - INFO: )[^ ]*pints_caller( |$)#\1pints_caller\2#' \
        -e '/^Traceback /,/^(RuntimeError|OSError)/{/^(RuntimeError|OSError)/!d;}' \
        -e 's/^OSError: .*/OSError: MESSAGE/' \
        ${THREADS:+-e 's/--thread 4( |$)/--thread N\1/' -e "s/--thread $THREADS( |$)/--thread N\1/" -e 's/thread_n: [0-9]+/thread_n: N/'}
}

# With --thread > 1 PINTS's workers log their per-contig lines in completion
# order; sort each run of them. One-thread goldens are compared as written.
unorder() {
    awk '
        function flush() { if (n) { for (i = 1; i <= n; i++) print run[i] | "LC_ALL=C sort"; close("LC_ALL=C sort"); n = 0 } }
        / INFO: (Minimum mu in local environment|Peaks with densities higher than) / { run[++n] = $0; next }
        { flush(); print; fflush() }
        END { flush() }'
}

passed=0
failed=0
skipped=0
report() { # report <status> <case> <what>
    if [ "$1" = PASS ]; then passed=$((passed + 1)); else failed=$((failed + 1)); fi
    printf '%s %s %s\n' "$1" "$2" "$3"
}
check() { # check <case> <what> <expected> <actual>
    if cmp -s "$3" "$4"; then report PASS "$1" "$2"; else report FAIL "$1" "$2"; fi
}

for dir in "$golden"/*/; do
    name="$(basename "$dir")"
    [ "$name" = inputs ] && continue
    case "$name" in *"${1:-}"*) ;; *) continue ;; esac
    work="${KEEP:-$tmp/work}/$name"
    rm -rf "$work"
    mkdir -p "$work"
    if [ -f "$dir/input" ]; then
        read -r reference digest _ <"$dir/input"
        case "$reference" in
        inputs/*) source="$golden/$reference" ;;
        *) source="$data/${reference#\$NASCENT_BLOOD/}" ;;
        esac
        if [ ! -f "$source" ]; then
            echo "SKIP $name (missing $source)"
            skipped=$((skipped + 1))
            continue
        fi
        if [ "$(sha256_of "$source")" != "$digest" ]; then
            report FAIL "$name" "input checksum"
            continue
        fi
        cp "$source" "$work/"
    fi
    args=()
    previous=""
    while IFS= read -r arg || [ -n "$arg" ]; do
        if [ -n "${THREADS:-}" ] && [ "$previous" = --thread ] && [ "$arg" = 4 ]; then
            args+=("$THREADS")
        else
            args+=("$arg")
        fi
        previous="$arg"
    done <"$dir/argv"
    (cd "$work" && "$tmp/path/pints_caller" "${args[@]}" >"$tmp/stdout" 2>"$tmp/stderr")
    status=$?

    order=cat
    if grep -A1 -x -- '--thread' "$dir/argv" | grep -qx 4; then order=unorder; fi
    expected="$(cat "$dir/exit")"
    if [ "$status" = "$expected" ]; then report PASS "$name" "exit=$status"; else report FAIL "$name" "exit=$status want=$expected"; fi
    # --help shows the PID as the --file-prefix default.
    pid_mask() { sed -E '/prefix to all intermediate files/s/\(default: [0-9]+\)/(default: PID)/'; }
    pid_mask <"$dir/stdout" >"$tmp/want"
    pid_mask <"$tmp/stdout" >"$tmp/got"
    check "$name" stdout "$tmp/want" "$tmp/got"
    if [ "$expected" = 2 ]; then
        check "$name" stderr "$dir/stderr" "$tmp/stderr"
    else
        grep '^PINTS - Caller' "$dir/stderr" | mask 18 | $order >"$tmp/want"
        grep '^PINTS - Caller' "$tmp/stderr" | mask 18 | $order >"$tmp/got"
        [ -s "$tmp/want" ] && check "$name" "stderr(masked)" "$tmp/want" "$tmp/got"
    fi
    for file in "$dir"out/*; do
        [ -e "$file" ] || continue
        base="$(basename "$file")"
        if [ "$base" = peakcalling.log ]; then
            mask 23 <"$file" | $order >"$tmp/want"
            cat "$work"/peakcalling_*.log 2>/dev/null | mask 23 | $order >"$tmp/got"
            check "$name" "log(masked)" "$tmp/want" "$tmp/got"
        else
            check "$name" "$base" "$file" "$work/$base"
        fi
    done
    # Nothing extra: a peak file the oracle did not write must not appear.
    for file in "$work"/*_peaks.bed; do
        [ -e "$file" ] || continue
        [ -e "$dir/out/$(basename "$file")" ] || report FAIL "$name" "unexpected $(basename "$file")"
    done
done
echo "parity: $passed passed, $failed failed, $skipped skipped"
[ -z "${REQUIRE_ALL:-}" ] || [ "$skipped" = 0 ] || exit 1
[ "$failed" = 0 ]
