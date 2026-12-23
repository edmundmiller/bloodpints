# PORTMAP: pypints 1.1.13 `pints_caller` to `bloodpints`

Source: `pints/` at b7be2fb. Scope: what `pints_caller` reaches with BAM input.
Status: **done** (covered by `scripts/parity.sh`), **rejected** (clear error),
**n/a** (not needed natively).

## Control flow

| PINTS | bloodpints | library calls it depends on | status |
|---|---|---|---|
| `scripts/pints_caller` argparse | `cli/args.blood` `parse_args` | argparse abbreviation, errors, exit 2; `int`, `float`, `str` | done |
| `--help` / `-v` | `cli/help.blood`, `main.blood` | captured argparse text | done |
| (none) | `main.blood`: under a name other than `pints_caller`, `--version` prints bloodpints' own version and `--upstream-version` prints 1.1.13 | | bloodpints only |
| log handlers | `cli/log.blood` | `logging`, `time.strftime` | done |
| `calling_engine.peak_calling` | `calling/driver.blood` `call_peaks` | | done |
| `runtime_check`, `check_update` | | bgzip, tabix, bedtools, pypi | n/a (no update check) |
| `show_parameter_info` | `driver.blood` `log_parameters` | `str()` of each value | done |
| `handle_exception` | logged message, exit 1 | | done, without tracebacks |
| `sys.exit(-1)` when `pysam.AlignmentFile` raises | `input/bam.blood` `open_alignments`, exit 255 | htslib format, EOF marker and header checks | done |

## Input (`io_engine`)

| PINTS | bloodpints | library calls | status |
|---|---|---|---|
| `get_read_signal` | `input/bam.blood` `load_coverage` | `pysam.AlignmentFile` (vendored bloodqc reader) | done |
| `BamParsers.*` (12 read rules) | `count_read` + `driver.blood` `read_rule` | `reference_start`, `reference_end` (`bam_endpos`) | done |
| dense `uint32` arrays, `.npy` cache | sorted sparse `Track` per contig strand | numpy negative-index wrap, IndexError | done; no cache reuse |
| `get_coverage_bw` | | pyBigWig | rejected |
| `normalize_using_input` (`--ct-*`) | | | rejected |
| `parse_gtf`, `cut_peaks_dry_run` (`--annotation-gtf`) | | | rejected |
| `peak_bed_to_gtf`, plots (`--debug`) | | matplotlib | rejected |
| `index_bed_file`, `TabixFile.fetch` | binary search over sorted rows | htslib tabix overlap | done |

## Elements (`calling_engine`)

| PINTS | bloodpints | library calls | status |
|---|---|---|---|
| `merge_covs`, `sliding_window` | `calling/subpeaks.blood` `define_elements` | trailing partial window is dropped | done |
| pybedtools `merge` of windows | same | bookended windows merge | done |
| `cut_peaks` | `cut_peaks` | `scipy.signal.find_peaks`, `peak_widths(rel_height=1)` | done |
| `quasi_max_score_segment`, `merge_intervals` | `join_forward`, `join_backward`, `merge_spans` | | done |
| `unified_element_definition` | `define_elements` | `np.argmax` | done |

## Testing (`calling_engine`, `stats_engine`)

| PINTS | bloodpints | library calls | status |
|---|---|---|---|
| `check_window_chromosome`, fit loop | `calling/chromosome.blood` `element_stats` | `"%f"` round trip of mu, pi | done |
| mu floor, ELER threshold | `thresholds` | `np.quantile`, `np.log1p`, `np.log10`, `np.expm1` | done |
| `get_elbow` | `elbow_y` | `np.cross`, `np.linalg.norm`, `nanmax` | done |
| `check_window` | `calling/ler.blood` `element_pvalue` | `np.mean` | done |
| `IQR.atom_ler`, `bgIQR`, `pkIQR` | `plan_ler`, `judge_ler`, `local_background` | `np.quantile`, Python slice wrap | done |
| `ZIP.fit`, `zip_moment_estimators`, `Poisson.fit` | `calling/fit.blood` | `np.var`, pairwise `np.sum` (8192 buffer), `poisson.pmf`, `np.exp`, `np.log` | done |
| `ZIP.sf`, `Poisson.sf` | `math/cephes.blood` `poisson_sf` | `scipy.stats.poisson.sf` = cephes `igam` | done |
| `var_peak` | not computed (never read downstream) | | n/a |

## Filtering and pairing

| PINTS | bloodpints | library calls | status |
|---|---|---|---|
| `stratified_filtering` | `calling/filtering.blood` | `Series.quantile`, `poisson.sf` | done |
| `independent_filtering` | same | `np.arange`, `multipletests` | done |
| `multipletests` fdr_bh, bonferroni, fdr_tsbh, fdr_tsbky | `adjust_sorted`, `bh_sorted` | statsmodels 0.14.3 | done |
| `read_csv` / `to_csv` round trips | `math/pyformat.blood` | `precise_xstrtod` (not correctly rounded), `repr` | done |
| `merge_opposite_peaks` | `calling/pairing.blood` `find_partner`, `pair_strand` | tabix fetch, `np.argmin` | done |
| `pair`: `cat`, `sort`, `merge -c`, `idxmax` | `merge_pairs`, `singles_text` | bedtools 2.31.1; libstdc++ `std::sort` (`calling/bedsort.blood`) | done |
| `on_the_fly_qc` | `driver.blood` | `.mmp`, `.tpt` kept in memory | done |
| `housekeeping` | nothing to delete | | n/a |
| `inferring_elements_from_other_reps` | | | rejected (one BAM) |
| `get_epig_annotation`, `annotate_tre_with_epig_info` | | web server, bigBed | rejected |

## Numerics

| dependency | bloodpints | checked by |
|---|---|---|
| glibc 2.37 `exp`, `log`, `pow` | `math/libm.blood` + tables dumped from the container | `scripts/mathcheck.sh` |
| glibc `log1p`, `expm1`, `log10` | `math/fdlibm.blood` | same |
| cephes `igam`, `igamc`, `lgam`, `erfc` | `math/cephes.blood` | same |
| numpy pairwise sum, quantile | `math/numpy.blood`, `calling/fit.blood` | unit tests, goldens |
| `repr`, `"%f"`, pandas float parser | `math/pyformat.blood` | `mathcheck.sh` |

The host libm is not called: macOS differs from the oracle's glibc by one ulp
often enough to change printed p-values. No FFI is needed, so the same code
gives the same bits on every target. This departs from the program-wide rule of
calling system libm through FFI; the program lead approved the port instead.

**FMA/AVX2 caveat.** The port follows glibc's SSE2 code path, which is what the
oracle ran: linux/amd64 under Rosetta, without AVX or FMA. On a real x86-64 host
with FMA and AVX2, glibc and numpy may dispatch to other routines, so PINTS
itself may differ there from these results in the last digit. That has not been
measured. bloodpints gives the oracle's bits on every host.

## Exit status of bad input

`pints_caller` exits 255 when pysam cannot open the input, and so does
bloodpints: unreadable path or directory, not BGZF, no EOF marker (any
truncation), damaged or cut header, no reference sequences. A problem found
after the header (bad record, damaged block) exits 1.

Differences, all of which PINTS reads or refuses at open and bloodpints refuses
differently:

- SAM and CRAM exit 1 (PINTS reads them). bgzipped SAM exits 255.
- Headers htslib accepts but the vendored reader rejects (zero-length contig,
  `@SQ` lines that disagree with the dictionary) exit 1.
- A junk line in the header text is ignored, and a zero-length reference name
  exits 1; PINTS exits 255 for both.

## PINTS behaviour kept on purpose

- Independent filtering of large peaks picks its read-count cutoff at FDR 0.1,
  because `stratified_filtering` does not pass `fdr_target` on. The final
  `padj < --fdr-target` cut still applies to them.
- `--stringent-pairs-only` does nothing (the code reads `stringent_only`).
- When only one strand has pairs, the bidirectional and divergent files hold
  (signal end, opposite start, opposite end) as their coordinates.
- `--peak-width` is accepted and unused.
- The last partial 100 bp window of a contig is never scanned.
- A strand with no candidate elements anywhere ends the run with
  `No signal found across all chromosomes!`.
