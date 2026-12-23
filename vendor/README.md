# Vendored code

`bloodqc/` holds the BAM/BGZF reader from Edmund Miller's Blood rewrite of
RustQC (GPL-3.0-or-later, not yet published), copied at commit
`16526480f1507f5852e00420f0b003db01e42b96`.

Each `.blood` file is the original plus a two line header; `shim.blood` and
`package.blood` are ours. A Blood path dependency would need a workspace at a
common ancestor of both repositories, which is why this is a copy. The only
importer is `input/bam.blood`, so switching to an extracted package is a change
to that file and to `package.blood`.

Verify, with a checkout of that repository: `BLOODQC_REPO=dir scripts/check_vendor.sh`.
