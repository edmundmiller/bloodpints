#!/usr/bin/env python3
"""Run every golden case through the real pints_caller (inside the container).

Usage: make_golden.py <golden> <fixtures/bams/pints> [case-name-substring]
"""

import hashlib
import multiprocessing
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from golden_cases import cases  # noqa: E402

GOLDEN, FIXTURES = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3] if len(sys.argv) > 3 else ""


def locate(source):
    """(path inside the container, reference recorded in the golden)."""
    kind, stem = source.split(":")
    if kind == "inputs":
        return os.path.join(GOLDEN, "inputs", stem + ".bam"), "inputs/%s.bam" % stem
    return os.path.join(FIXTURES, stem + ".bam"), "$NASCENT_BLOOD/fixtures/bams/pints/%s.bam" % stem


def put(path, data):
    with open(path, "wb") as fh:
        fh.write(data)


def run(case):
    name, source, args = case
    target = os.path.join(GOLDEN, name)
    shutil.rmtree(target, ignore_errors=True)
    os.makedirs(os.path.join(target, "out"))
    with tempfile.TemporaryDirectory() as work:
        argv, bam = list(args), None
        if source is not None:
            path, reference = locate(source)
            bam = os.path.basename(path)
            shutil.copy(path, os.path.join(work, bam))
            argv = ["--bam-file", bam] + argv
            with open(path, "rb") as fh:
                digest = hashlib.sha256(fh.read()).hexdigest()
            put(os.path.join(target, "input"), ("%s %s %d\n" % (reference, digest, os.path.getsize(path))).encode())
        done = subprocess.run(["pints_caller"] + argv, cwd=work, capture_output=True, env=dict(os.environ, HOME=work))
        put(os.path.join(target, "argv"), "".join(a + "\n" for a in argv).encode())
        put(os.path.join(target, "exit"), b"%d\n" % done.returncode)
        put(os.path.join(target, "stdout"), done.stdout)
        put(os.path.join(target, "stderr"), done.stderr)
        listing = []
        for entry in sorted(os.listdir(work)):
            if entry == bam or os.path.isdir(os.path.join(work, entry)):
                continue
            log = re.fullmatch(r"peakcalling_[0-9_]+\.log", entry)
            listing.append("peakcalling.log" if log else entry)
            if log or re.fullmatch(r".*_[0-9]+_(divergent|bidirectional|unidirectional)_peaks\.bed", entry) and "_sig_" not in entry:
                shutil.copy(os.path.join(work, entry), os.path.join(target, "out", "peakcalling.log" if log else entry))
        put(os.path.join(target, "files.txt"), "".join(x + "\n" for x in listing).encode())
    if not os.listdir(os.path.join(target, "out")):
        os.rmdir(os.path.join(target, "out"))
    return name, done.returncode


if __name__ == "__main__":
    selected = [c for c in cases() if ONLY in c[0]]
    with multiprocessing.Pool(4) as pool:
        for name, code in pool.imap_unordered(run, selected):
            print("%-28s exit %d" % (name, code), flush=True)
