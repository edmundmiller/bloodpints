# Goldens: what pypints 1.1.13 did

Each directory is one `pints_caller` invocation in the pinned nascent container
(`pybedtools_bedtools_htslib_pip_pypints@sha256:3862ae28…`, linux/amd64 under
Rosetta: numpy dispatches no AVX there). `scripts/parity.sh` replays them
against `bloodpints` without docker. `scripts/make_golden.sh [name]`
regenerates them.

| file | content |
|---|---|
| `argv` | arguments, one per line |
| `input` | `<path> <sha256> <size>`; `inputs/…` is committed here; `$NASCENT_BLOOD/…` are nf-core/nascent's merged test-profile BAMs, fetched by `scripts/fetch_fixtures.sh` |
| `exit`, `stdout`, `stderr` | as captured |
| `out/` | the three peak BEDs and the log (renamed `peakcalling.log`) |
| `files.txt` | every file PINTS left behind |

PINTS also leaves debris that nascent neither publishes nor reads: `.csi`
indexes of deleted files, and `.npy`, `.bed.gz`, `.mmp`, `.tpt` or `*_sig_*`
files after a failure. `files.txt` names them; they are not stored or
reproduced.

## Masks

Peak BEDs: none. Compared with `cmp`.

Log and `PINTS - Caller` stderr lines:
1. the timestamp;
2. the program path on the line after `Command`;
3. Python traceback frames between `Uncaught exception` and the `RuntimeError:`
   or `OSError:` line, and the text after `OSError:` (pysam's and htslib's
   wording);
4. for `--thread 4` goldens only, runs of the per-contig `Minimum mu` /
   `Peaks with densities` lines are sorted: PINTS's forked workers write them in
   completion order. `multi-thread1` checks header order unsorted;
5. with `THREADS=n`, the echoed thread count.

Other stderr: exit-2 (usage) stderr is compared whole. For runtime failures only
the logged lines are compared; Python's traceback is not reproduced, and neither
are the `PINTS.IO-engine` or htslib lines of an input that cannot be opened.
`--help` shows the PID as the `--file-prefix` default, so that number is masked.

## Cases

| cases | what they pin |
|---|---|
| `{cd4,jurkat}-{chr21,allchr}` | nascent's commands on its test data, with and without `--chromosome-start-with` |
| `…-disable-small` | the same with the test profile's `--disable-small` (any case name) |
| `{cd4,jurkat}-{PROseq,PROcap}`, `-sub10` | strand flip; a 10% subsample |
| `paired-*` | every `--exp-type`, `--reverse-complement`, `--mapq-threshold`; soft clips, indels, splicing, `CG` long CIGAR, unmapped mates |
| `multi*` | contigs out of name order, one empty, one outside the prefix, `--filters`; every option that changes results |
| `mixed*` | both strands, every option that changes results |
| `dense*` | >1000 fitted elements: the `--min-mu-percent` override, the short-peak warning, `--strict-qc` failure, `bedtools sort` ties |
| `onesided*` | only one strand pairs: PINTS reads a 16 column file with 8 names, so the coordinates come out shifted |
| `multi-fdr05`, `mixed-tsbh/tsbky` | independent filtering picks the large-peak read-count cutoff at FDR 0.1 whatever `--fdr-target` says (PINTS bug) |
| `nopeaks`, `empty`, `plusonly`, `no-contig` | success with an empty file; `No signal found` exit 1 |
| `broken-*` | not a BAM, no BGZF EOF marker, cut file, cut header: exit 255; a bad record or a damaged block after the header: exit 1 |
| `cli-*` | version, help, argparse errors, abbreviated flags, missing BAM |
