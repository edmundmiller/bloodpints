"""The oracle invocations kept as goldens: (name, input, extra pints_caller args).

`input` is None, "inputs:<stem>" (golden/inputs) or "fixture:<stem>" (nf-core/nascent's merged test
BAMs, see fetch_fixtures.sh). The input is passed as `--bam-file <stem>.bam`.
"""

# What nf-core/nascent adds to every PINTS_CALLER command.
NASCENT = ["--save-to", ".", "--file-prefix", "p", "--thread", "4", "--dont-check-updates"]
GRO = ["--exp-type", "GROseq"]
CHR21 = ["--chromosome-start-with", "chr21"]
SMALL = [("", []), ("-disable-small", ["--disable-small"])]


def cases():
    out = []

    def add(name, source, *args):
        out.append((name, source, NASCENT + [a for group in args for a in group]))

    for group in ("cd4", "jurkat"):
        fixture = "fixture:" + group
        for suffix, small in SMALL:
            add(group + "-chr21" + suffix, fixture, GRO, CHR21, small)
            add(group + "-allchr" + suffix, fixture, GRO, small)
            add(group + "-sub10" + suffix, "inputs:%s_sub10" % group, GRO, CHR21, small)
            for assay in ("PROseq", "PROcap"):
                add("%s-%s%s" % (group, assay, suffix), fixture, ["--exp-type", assay], CHR21, small)

    # Edge inputs.
    for suffix, small in SMALL:
        add("nopeaks" + suffix, "inputs:nopeaks", GRO, small)
        add("mixed" + suffix, "inputs:mixed", GRO, small)
        add("onesided" + suffix, "inputs:onesided", GRO, small)
        add("onesided-rev" + suffix, "inputs:onesided_rev", GRO, small)
        add("multi" + suffix, "inputs:multi", GRO, small)
        add("dense" + suffix, "inputs:dense", GRO, small)
    add("empty", "inputs:empty", GRO)
    add("plusonly", "inputs:plusonly", GRO)
    add("no-contig", "inputs:mixed", GRO, ["--chromosome-start-with", "zzz"])
    add("multi-chr1", "inputs:multi", GRO, ["--chromosome-start-with", "chr1"])
    add("multi-filters", "inputs:multi", GRO, ["--filters", "M", "Emp"])
    add("multi-noprefix", "inputs:multi", GRO, ["--chromosome-start-with", ""])

    # With one worker PINTS logs contigs in header order.
    out.append(("multi-thread1", "inputs:multi", ["--save-to", ".", "--file-prefix", "p", "--thread", "1",
                                                  "--dont-check-updates"] + GRO))
    add("multi-fdr05-disable-small", "inputs:multi", GRO, ["--fdr-target", "0.5", "--disable-small"])
    add("dense-fdr001", "inputs:dense", GRO, ["--fdr-target", "0.01"])

    # Read-end rules, on paired-end data with clips, indels and splicing.
    for assay in ("GROseq", "PROseq", "PROcap", "GROcap", "CAGE", "NETCAGE", "RAMPAGE", "STRIPEseq", "csRNAseq",
                  "CoPRO", "R_5", "R_3", "R1_5", "R1_3", "R2_5", "R2_3"):
        add("paired-" + assay, "inputs:paired", ["--exp-type", assay])
    add("paired-default-exptype", "inputs:paired")
    add("paired-R_5-rc", "inputs:paired", ["--exp-type", "R_5", "--reverse-complement"])
    add("paired-R1_3-rc", "inputs:paired", ["--exp-type", "R1_3", "--reverse-complement"])
    add("paired-mapq0", "inputs:paired", ["--exp-type", "R_5", "--mapq-threshold", "0"])
    add("paired-mapq255", "inputs:paired", ["--exp-type", "R_5", "--mapq-threshold", "61"])

    # Every other flag that changes results.
    for name, extra in [
        ("poisson", ["--model", "Poisson"]),
        ("pkiqr", ["--IQR-strategy", "pkIQR"]),
        ("bonferroni", ["--adjust-method", "bonferroni"]),
        ("tsbh", ["--adjust-method", "fdr_tsbh", "--fdr-target", "0.3"]),
        ("tsbky", ["--adjust-method", "fdr_tsbky", "--fdr-target", "0.3"]),
        ("no-ler", ["--disable-ler"]),
        ("no-eler", ["--disable-eler"]),
        ("fdr05", ["--fdr-target", "0.5"]),
        ("sticks", ["--remove-sticks"]),
        ("close1000", ["--close-threshold", "1000", "--min-length-opposite-peaks", "10"]),
        ("small10", ["--small-peak-threshold", "10"]),
        ("top90-mu50", ["--top-peak-threshold", "0.9", "--min-mu-percent", "0.5"]),
        ("alpha0", ["--alpha", "0.0", "--ce-trigger", "10", "--peak-distance", "5"]),
        ("alpha1", ["--donor-tolerance", "1", "--ce-trigger", "0", "--peak-distance", "0"]),
        ("maxwindow", ["--max-window-size", "60", "--div-size-min", "90", "--summit-dist-min", "40"]),
        ("noqc", ["--disable-qc"]),
        ("eler3", ["--eler-lower-bound", "3", "--stringent-pairs-only"]),
        ("strictqc", ["--strict-qc"]),
    ]:
        add("mixed-" + name, "inputs:mixed", GRO, extra)
        add("multi-" + name, "inputs:multi", GRO, extra)
    add("dense-strictqc", "inputs:dense", GRO, ["--strict-qc"])
    add("dense-pkiqr", "inputs:dense", GRO, ["--IQR-strategy", "pkIQR"])
    add("dense-noqc", "inputs:dense", GRO, ["--disable-qc", "--min-mu-percent", "0.02"])

    # Inputs pysam cannot open exit 255; failures while reading records exit 1.
    for stem in ("not_bam", "no_eof", "cut", "cut_header", "bad_record", "bad_block"):
        add("broken-" + stem.replace("_", "-"), "inputs:" + stem, GRO)

    # Command line handling.
    out.append(("cli-version", None, ["--version"]))
    out.append(("cli-help", None, ["--help"]))
    out.append(("cli-no-prefix", None, ["--bam-file", "x.bam"]))
    out.append(("cli-bad-exptype", None, ["--file-prefix", "p", "--exp-type", "BruUV"]))
    out.append(("cli-bad-int", None, ["--file-prefix", "p", "--thread", "four"]))
    out.append(("cli-missing-value", None, ["--file-prefix"]))
    out.append(("cli-unknown", None, ["--file-prefix", "p", "--nope", "1"]))
    out.append(("cli-ambiguous", None, ["--file-prefix", "p", "--ct-bw", "a"]))
    out.append(("cli-missing-bam", None, ["--file-prefix", "p", "--bam-file", "absent.bam", "--dont-check-updates"]))
    add("cli-abbrev", "inputs:mixed", ["--exp", "GROseq", "--chromosome-start=chr1", "--disable-sm"])

    names = [name for name, _, _ in out]
    assert len(names) == len(set(names)), "duplicate case names"
    return out
