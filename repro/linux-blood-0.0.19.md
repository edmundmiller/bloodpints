# Blood 0.0.19 on Linux: two problems and the workarounds here

Both seen on arm64 in `almalinux:8` (glibc 2.28) under Apple container, building
this package.

## Linking fails before glibc 2.34

Blood links only `-lm`, although its README supports glibc 2.27+:

    ld: ... in function `__blood_rt_init': undefined reference to `pthread_key_create'
    ld: ... undefined reference to `pthread_setspecific'
    ld: ... undefined reference to `dlsym'

Repro: `blood new hello && cd hello && blood build` on such a system.

Workaround: `BLOOD_CC=scripts/linux_cc.sh`, which adds `-lpthread -ldl` when
linking. `scripts/ci.sh` and `recipe/build.sh` set it.

## The native test runner does not run

With the link fixed, every `test` block is refused:

    refused bloodpints.argparse errors: incomplete native child window
    listed=0 picked=14 executed=0 passed=0 failed=0 skipped=0 refused=14

Workaround: `blood test --engine vm` on Linux (`scripts/ci.sh`). The native
build is covered by the parity goldens, and macOS runs the tests natively. Not
yet checked on a non-virtualised Linux host.
