#!/usr/bin/env python3
"""Write the small committed BAMs under golden/inputs/ (runs in the oracle container).

Usage: make_inputs.py <golden/inputs> <fixtures/bams/pints>
"""

import gzip
import os
import random
import struct
import sys

import pysam

OUT, FIXTURES = sys.argv[1], sys.argv[2]


def write(name, refs, reads):
    """reads: (tid, pos, flag, mapq, cigar tuples)."""
    header = {"HD": {"VN": "1.6", "SO": "coordinate"}, "SQ": [{"SN": n, "LN": l} for n, l in refs]}
    with pysam.AlignmentFile(os.path.join(OUT, name + ".bam"), "wb", header=header) as out:
        ordered = sorted(reads, key=lambda r: (r[0] < 0, r[0], r[1]))
        for i, (tid, pos, flag, mapq, cigar) in enumerate(ordered):
            read = pysam.AlignedSegment()
            read.query_name = "r%d" % i
            read.reference_id = tid
            read.reference_start = pos
            read.flag = flag
            read.mapq = mapq
            read.cigar = cigar
            length = sum(n for op, n in cigar if op in (0, 1, 4, 7, 8)) or 36
            read.query_sequence = "A" * length
            out.write(read)


def cluster(rng, tid, center, reverse, n, spread=8.0, limit=None):
    flag = 16 if reverse else 0
    out = []
    for _ in range(n):
        pos = max(0, center + int(rng.gauss(0, spread)))
        if reverse:
            pos = max(0, pos - 35)
        if limit is not None:
            pos = min(pos, limit - 40)
        out.append((tid, pos, flag, 60, [(0, 36)]))
    return out


def noise(rng, tid, length, n):
    return [(tid, rng.randrange(0, length - 40), rng.choice((0, 16)), 60, [(0, 36)]) for _ in range(n)]


def nopeaks():
    write("nopeaks", [("chr1", 100000), ("chr2", 50000)],
          [(0, i * 997 % 99000, 16 * (i % 2), 60, [(0, 36)]) for i in range(90)])


def empty():
    write("empty", [("chr1", 100000), ("chr2", 50000)], [])


def mixed():
    """Both strands; also a plus-strand-only twin that PINTS rejects."""
    rng = random.Random(5)
    reads = []
    for center in range(2000, 90000, 3000):
        reads += cluster(rng, 0, center, False, rng.randint(5, 200))
    write("plusonly", [("chr1", 100000), ("chr2", 50000)], reads)
    for center in range(2000, 90000, 6000):
        reads += cluster(rng, 0, center - 150, True, rng.randint(5, 200))
    reads += noise(rng, 0, 99000, 3000)
    write("mixed", [("chr1", 100000), ("chr2", 50000)], reads)


def onesided():
    """Pairs on one strand only: PINTS then reads that strand's 16 column file
    with 8 column names. `onesided_rev` is the same with the strands swapped."""
    rng = random.Random(11)
    reads = []
    for center in range(3000, 90000, 3000):
        reads += cluster(rng, 0, center, False, rng.randint(5, 200))
        # A thin opposite cluster: a pairing candidate that is not significant.
        reads += cluster(rng, 0, center - 120, True, 3, 6.0)
    for center in range(100000, 160000, 3000):
        reads += cluster(rng, 0, center, True, rng.randint(5, 200))
    reads += noise(rng, 0, 90000, 1500)
    reads += [(0, rng.randrange(98000, 170000), 16, 60, [(0, 36)]) for _ in range(1200)]
    write("onesided", [("chr1", 200000)], reads)
    write("onesided_rev", [("chr1", 200000)],
          [(tid, 200000 - pos - 36, flag ^ 16, mapq, cigar) for tid, pos, flag, mapq, cigar in reads])


def multi():
    """Several contigs out of name order, one without reads, one without the prefix."""
    rng = random.Random(17)
    refs = [("chr2", 60000), ("chr10", 40000), ("chr1", 80000), ("chrEmpty", 5000), ("scaffold_1", 30000),
            ("chrM", 16569)]
    reads = []
    for tid, (name, length) in enumerate(refs):
        if name == "chrEmpty":
            continue
        for center in range(1500, length - 1500, 2200):
            reads += cluster(rng, tid, center, False, rng.randint(1, 90), limit=length)
            if rng.random() < 0.7:
                reads += cluster(rng, tid, center - rng.randint(60, 350), True, rng.randint(1, 90), limit=length)
        reads += noise(rng, tid, length, length // 120)
    # Reads touching both contig ends, so local backgrounds are clipped.
    reads += cluster(rng, 2, 20, False, 40, limit=80000) + cluster(rng, 2, 79950, True, 40, limit=80000)
    write("multi", refs, reads)


def dense():
    """More than 1000 fitted elements on a near-empty background, deep sticks and
    towers: the --min-mu-percent override, the short-peak warning and ties."""
    rng = random.Random(23)
    length = 4_000_000
    reads = []
    for i in range(1400):
        center = 2000 + i * 2800 + rng.randint(-200, 200)
        size = rng.choice([4, 6, 9, 14, 20, 30, 60])
        reads += cluster(rng, 0, center, False, size, 6.0, limit=length)
        reads += cluster(rng, 0, center - rng.randint(50, 250), True, size, 6.0, limit=length)
        if i % 9 == 0:
            reads += [(0, center + 700, 0, 60, [(0, 36)])] * rng.randint(20, 90)
        if i % 37 == 0:
            reads += cluster(rng, 0, center + 1200, False, 900, 1.2, limit=length)
        if i % 41 == 0:
            for j in range(30):
                reads += cluster(rng, 0, center + 100 + j * 14, False, rng.randint(1, 60), 1.0, limit=length)
    write("dense", [("chr1", length)], reads)


def paired():
    """Paired-end flags, soft clips, indels, splicing, long CIGARs, MAPQ range."""
    rng = random.Random(29)
    refs = [("chr1", 120000), ("chrX", 60000)]
    cigars = [[(0, 50)], [(4, 5), (0, 45)], [(0, 45), (4, 5)], [(0, 20), (2, 4), (0, 30)],
              [(0, 25), (1, 3), (0, 22)], [(0, 20), (3, 800), (0, 30)], [(5, 6), (7, 30), (8, 2), (7, 18)],
              [(0, 1)], [(4, 10), (0, 30), (6, 2), (0, 10)]]
    reads = []
    for tid, (_, length) in enumerate(refs):
        for center in range(2000, length - 3000, 1700):
            strand = rng.random() < 0.5
            for _ in range(rng.randint(5, 90)):
                pos = max(0, center + int(rng.gauss(0, 10)))
                reverse = strand if rng.random() < 0.8 else not strand
                first = 0x40 if rng.random() < 0.5 else 0x80
                flag = 1 | first | (16 if reverse else 0)
                if rng.random() < 0.05:
                    flag |= rng.choice((0x100, 0x400, 0x800, 0x200))
                mapq = rng.choice((0, 10, 29, 30, 31, 60, 60, 60, 60, 255))
                reads.append((tid, pos, flag, mapq, rng.choice(cigars)))
        for _ in range(length // 90):
            first = 0x40 if rng.random() < 0.5 else 0x80
            reads.append((tid, rng.randrange(0, length - 2000), 1 | first | rng.choice((0, 16)), 60, [(0, 50)]))
        # Placed but unmapped mates, and unplaced reads.
        reads += [(tid, rng.randrange(0, length - 2000), 1 | 4 | 0x40, 0, []) for _ in range(40)]
    # A CIGAR past 65535 operations is stored in the CG tag.
    reads.append((0, 50000, 1 | 0x80, 60, [(0, 1), (2, 1)] * 33000 + [(0, 1)]))
    reads += [(-1, -1, 4, 0, []) for _ in range(20)]
    write("paired", refs, reads)


def broken():
    """Inputs pysam refuses to open (PINTS exits 255) and records it fails on
    later (exit 1). Cut from `multi.bam`, so `multi` must be written first."""
    def put(name, data):
        with open(os.path.join(OUT, name + ".bam"), "wb") as fh:
            fh.write(data)

    def bgzf(name, raw):
        with pysam.BGZFile(os.path.join(OUT, name + ".bam"), "wb") as fh:
            fh.write(raw)

    with open(os.path.join(OUT, "multi.bam"), "rb") as fh:
        packed = fh.read()
    raw = gzip.decompress(packed)
    # Offset of the first record: magic, text, then the reference dictionary.
    at = 8 + struct.unpack_from("<i", raw, 4)[0]
    count, at = struct.unpack_from("<i", raw, at)[0], at + 4
    for _ in range(count):
        at += 8 + struct.unpack_from("<i", raw, at)[0]
    header_end = at
    for _ in range(400):
        at += 4 + struct.unpack_from("<i", raw, at)[0]

    put("not_bam", b"not a BAM file\n" * 100)
    put("no_eof", packed[:-28])
    put("cut", packed[:len(packed) // 2])
    bgzf("cut_header", raw[:header_end - 6])
    bgzf("bad_record", raw[:at + 4] + struct.pack("<i", 99) + raw[at + 8:])
    # Flip the CRC of the second BGZF block, the first one holding records.
    second = struct.unpack_from("<H", packed, 16)[0] + 1
    crc = second + struct.unpack_from("<H", packed, second + 16)[0] + 1 - 8
    put("bad_block", packed[:crc] + bytes([packed[crc] ^ 1]) + packed[crc + 1:])


def subsample():
    """About a tenth of each nascent PINTS fixture, keeping order."""
    for name in ("cd4", "jurkat"):
        rng = random.Random(name)
        with pysam.AlignmentFile(os.path.join(FIXTURES, name + ".bam")) as source, \
                pysam.AlignmentFile(os.path.join(OUT, name + "_sub10.bam"), "wb", template=source) as out:
            for read in source:
                if rng.random() < 0.1:
                    out.write(read)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for build in (nopeaks, empty, mixed, onesided, multi, dense, paired, broken, subsample):
        build()
