#!/bin/bash
set -euxo pipefail

export PATH="$SRC_DIR/blood:$PATH"
export HOME="$SRC_DIR/home"
mkdir -p "$HOME"
# Do not tune for the build machine's CPU.
[[ "$(uname -m)" != x86_64 ]] || export BLOOD_CPU=generic

if [[ "$(uname -s)" == Linux ]]; then
    # conda-forge clang, pointed at the sysroot and GCC runtime of compiler('c').
    # Blood's own --target is dropped so that clang sees conda's triplet.
    cat > "$SRC_DIR/conda-clang" <<CLANG
#!/bin/bash
args=()
for a in "\$@"; do [[ "\$a" == --target=* ]] || args+=("\$a"); done
exec "$BUILD_PREFIX/bin/clang" --target="$HOST" --sysroot="$CONDA_BUILD_SYSROOT" \\
    --gcc-toolchain="$BUILD_PREFIX" -fuse-ld=lld "\${args[@]}"
CLANG
    chmod +x "$SRC_DIR/conda-clang"
    # Adds the libraries Blood omits for glibc < 2.34.
    export BLOOD_CC="$SRC_DIR/src/scripts/linux_cc.sh" BLOOD_CLANG="$SRC_DIR/conda-clang"
else
    export BLOOD_CC="$CC"
fi

cd "$SRC_DIR/src"
blood build bloodpints.main --release -o "$SRC_DIR/bloodpints"

install -d "$PREFIX/bin"
install -m 755 "$SRC_DIR/bloodpints" "$PREFIX/bin/bloodpints"
ln -s bloodpints "$PREFIX/bin/pints_caller"
