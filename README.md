# bloodpints

A native drop-in replacement for `pints_caller` from
[PINTS](https://github.com/hyulab/PINTS) (pypints 1.1.13), written in
[Blood](https://blood-lang.org). It calls peaks from a BAM file of nascent
transcript data with no Python, bedtools, htslib or tabix at run time.

## What it replaces

The command [nf-core/nascent](https://github.com/nf-core/nascent) runs:

```sh
pints_caller --bam-file sample.bam --save-to . --file-prefix sample \
    --thread 4 --dont-check-updates --exp-type GROseq \
    [--chromosome-start-with chr1] [--disable-small]
```

It writes `<prefix>_1_{divergent,bidirectional,unidirectional}_peaks.bed` and
`peakcalling_*.log`. All `--exp-type` values are supported, as are the flags
that change peak calling.

Not supported (refused with an error):

- BigWig input (`--bw-pl`, `--bw-mn`)
- control/input tracks (`--ct-bam`, `--ct-bw-pl`, `--ct-bw-mn`)
- more than one `--bam-file` per run
- `--annotation-gtf`, `--epig-annotation`, `--debug`
- PINTS's other commands (`pints_boundary_extender`, `pints_normalizer`,
  `pints_visualizer`)

## Parity

The peak BED files are byte-identical to pypints 1.1.13 with the dependency
versions nf-core/nascent pins (numpy 2.1.1, scipy 1.14.1, pandas 2.2.3,
statsmodels 0.14.3, bedtools 2.31.1), run as linux/amd64. Log files match after
masking timestamps, the program path and Python traceback text.

`golden/` holds the captured output of the real `pints_caller` for each case
([golden/README.md](golden/README.md) lists cases and masks).
`scripts/parity.sh` replays them against this binary without containers, and CI
runs it on Linux x86-64, Linux arm64 and macOS arm64. Parity is claimed for
what those cases cover, not for every possible input.

## Limits

- Input must be a BGZF-compressed BAM. SAM and CRAM exit 1 (PINTS reads them).
- Exit status follows PINTS: 2 for usage errors, 255 when the input cannot be
  opened, 1 for other failures. Python tracebacks are not reproduced, and a few
  malformed headers exit 1 where PINTS exits 255.
- Intermediate files PINTS leaves behind (`.csi`, `.npy`, `.mmp`, ...) are not
  written.
- The reference results come from glibc's non-FMA code path. On x86-64 hosts
  with FMA and AVX2, PINTS itself may differ from them in a last digit (not
  measured). bloodpints gives the same bits on every host.
- PINTS bugs are reproduced on purpose.

[PORTMAP.md](PORTMAP.md) maps each PINTS function to its counterpart and lists
every difference.

## Install

**Bioconda** (not released yet; recipe in [recipe/](recipe/)):

```sh
conda install -c conda-forge -c bioconda bloodpints
```

bioconda's Linux build images are too old to run Blood, so the recipe builds from
the release's `-conda-src` archive: the source plus the LLVM IR Blood emits for
each platform (`scripts/package-source.sh`), compiled with conda's clang.

**Release tarballs**: download the one for your platform and
`SHA256SUMS` from the releases page, then

```sh
sha256sum --check --ignore-missing SHA256SUMS
tar -xzf bloodpints-0.1.1-linux-x86_64.tar.gz
export PATH="$PWD/bloodpints-0.1.1-linux-x86_64/bin:$PATH"
```

**From source** (Blood 0.0.19):

```sh
scripts/install_blood.sh ~/blood-0.0.19 && export PATH="$HOME/blood-0.0.19:$PATH"
blood build bloodpints.main --release -o ~/.local/bin/bloodpints
ln -s bloodpints ~/.local/bin/pints_caller
```

Keep the symlink outside the checkout: Blood will not load a package directory
that contains one.

Linux needs Clang 16 or newer to build. On x86-64 set `BLOOD_CPU=generic` to get
a binary that runs on any x86-64 CPU. With glibc older than 2.34, also
`export BLOOD_CC="$PWD/scripts/linux_cc.sh"`
([why](repro/linux-blood-0.0.19.md)).

The release binaries are built for glibc 2.28 (AlmaLinux 8) or newer, and for
macOS 15 or newer.

## Command names and versions

The package installs `bloodpints` and a `pints_caller` symlink to it. Peak
calling is the same under either name.

| command | prints |
|---|---|
| `pints_caller --version` | `1.1.13`, the PINTS version it reproduces |
| `bloodpints --version` | the bloodpints release, e.g. `0.1.1` |
| `bloodpints --upstream-version` | `1.1.13` |

Pipelines that record `$(pints_caller --version)` keep working unchanged; a
module written for bloodpints should record `bloodpints --version`. The log's
`PINTS version:` line stays `1.1.13`. The two packages both provide
`pints_caller`, so do not install bloodpints into an environment with pypints.

## Development

```sh
scripts/ci.sh    # test, check, lint, release build, parity
```

Sixteen parity cases read two BAM files too large for git;
`scripts/fetch_fixtures.sh` downloads them from the `fixtures-v1` release and
checks their sha256. `scripts/make_golden.sh` and `scripts/mathcheck.sh`
regenerate goldens and test the math against the original container (needs
docker).

## Credit and citation

The method, the algorithms and the command-line interface are PINTS, by Li Yao,
Haiyuan Yu and colleagues. Please cite:

> Yao L, Liang J, Ozer A, Leung AK-Y, Lis JT, Yu H. A comparison of experimental
> assays and analytical strategies for genome-wide identification of active
> enhancers in human cells. *Nature Biotechnology* 40, 1056–1065 (2022).
> <https://doi.org/10.1038/s41587-022-01211-7>

bloodpints is not affiliated with or endorsed by the PINTS authors.

## License

[GPL-3.0](LICENSE), as PINTS. Ported and linked third-party code is listed in
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
