#!/usr/bin/env python3
"""Inputs for, and the oracle side of, scripts/mathcheck.sh.

`gen` writes random operands (host). `oracle` runs inside the pinned container
and answers them with the functions PINTS actually calls.
"""

import io
import math
import random
import struct
import sys


def hexf(x):
    return "%016x" % struct.unpack("<Q", struct.pack("<d", x))[0]


def unhex(s):
    return struct.unpack("<d", struct.pack("<Q", int(s, 16)))[0]


def gen(n):
    rng = random.Random(1)
    wide = lambda: math.ldexp(rng.random() + 0.5, rng.randint(-40, 40))
    out = []
    one = {
        "exp": [lambda: -rng.random() * 40, lambda: -rng.random() * 800, lambda: rng.uniform(-1, 1), lambda: -wide()],
        "log": [lambda: rng.random(), lambda: rng.random() * 1e4, lambda: 1 + rng.uniform(-0.07, 0.07), wide],
        "log1p": [lambda: rng.random() * 100, lambda: -rng.random(), lambda: rng.uniform(-0.3, 0.45), wide],
        "expm1": [lambda: rng.random() * 8, lambda: rng.uniform(-1.1, 1.1), lambda: -wide(), lambda: rng.random() * 50],
        "log10": [lambda: float(rng.randint(1, 1000000)), wide],
        "lgam": [lambda: float(rng.randint(1, 3000)), lambda: rng.random() * 40 + 0.1, lambda: wide() + 1],
    }
    for name, makers in one.items():
        for i in range(n):
            out.append("%s %s" % (name, hexf(makers[i % len(makers)]())))
    for i in range(n):
        x = rng.random() * rng.choice([1.0, 2.0, 50.0]) + 1e-12
        y = float(rng.randint(1, 250)) if i % 2 else rng.uniform(-20, 20)
        out.append("pow %s %s" % (hexf(x), hexf(y)))
    for i in range(3 * n):
        kind = i % 6
        if kind == 0:
            k, m = rng.randint(0, 20), rng.random() * 30
        elif kind == 1:
            k = rng.randint(15, 260)
            m = (k + 1) * rng.uniform(0.6, 1.4)
        elif kind == 2:
            k = rng.randint(200, 5000)
            m = (k + 1) * rng.uniform(0.9, 1.1)
        elif kind == 3:
            k, m = rng.randint(0, 3), rng.random() * 3
        elif kind == 4:
            k, m = rng.random() * 100, rng.random() * 2
        else:
            k, m = rng.randint(0, 2000), rng.random() * 2000
        out.append("sf %s %s" % (hexf(float(k)), hexf(float(m))))
    for i in range(n):
        x = [wide(), rng.random() * 10, float(rng.randint(0, 10**6)), 10.0 ** rng.randint(-20, 25),
             rng.random() * 10.0 ** rng.randint(-300, 20), rng.randint(1, 999) / 128.0 ** 3][i % 6]
        out.append("repr %s" % hexf(x))
        out.append("fixed6 %s" % hexf(x))
        text = repr(x) if i % 3 else repr(rng.random() * 10.0 ** rng.randint(-30, 5))
        out.append("parse %s" % text)
    for i in range(400):
        size = rng.choice([1, 5, 16, 17, 18, 40, 100, 1000])
        distinct = rng.choice([1, 2, 3, size // 2 + 1, size * 4])
        starts = [rng.randrange(distinct) for _ in range(size)]
        if i % 5 == 0:
            starts.sort(reverse=i % 10 == 0)
        if i % 7 == 0:  # organ pipe, to push introsort towards its depth limit
            starts = sorted(starts)[::2] + sorted(starts)[1::2][::-1]
        out.append("bedsort %s" % ",".join(map(str, starts)))
    sys.stdout.write("\n".join(out) + "\n")


def bedtools_order(starts):
    import subprocess
    bed = "".join("chr1\t%s\t%d\t%d\n" % (s, int(s) + 1, i) for i, s in enumerate(starts.split(",")))
    done = subprocess.run(["bedtools", "sort", "-i", "stdin"], input=bed, capture_output=True, text=True, check=True)
    return ",".join(line.split("\t")[3] for line in done.stdout.splitlines())


def oracle():
    import numpy as np
    import pandas as pd
    from scipy.special import gammaln
    from scipy.stats import poisson

    lines = sys.stdin.read().split("\n")
    parsed = [x.split(" ") for x in lines if x]
    texts = [p[1] for p in parsed if p[0] == "parse"]
    frame = pd.read_csv(io.StringIO("\n".join(texts) + "\n"), header=None, names=["v"], dtype={"v": "float64"})
    parsed_values = iter(frame.v.tolist())
    sf = [p for p in parsed if p[0] == "sf"]
    sf_values = iter(poisson.sf(np.array([unhex(p[1]) for p in sf]), np.array([unhex(p[2]) for p in sf])).tolist())
    fns = {"exp": np.exp, "log": np.log, "log1p": np.log1p, "expm1": np.expm1, "log10": np.log10,
           "lgam": gammaln}
    out = []
    for p in parsed:
        name = p[0]
        if name == "parse":
            out.append(hexf(next(parsed_values)))
        elif name == "bedsort":
            out.append(bedtools_order(p[1]))
        elif name == "sf":
            out.append(hexf(next(sf_values)))
        elif name == "repr":
            out.append(repr(unhex(p[1])))
        elif name == "fixed6":
            out.append("%f" % unhex(p[1]))
        elif name == "pow":
            try:
                out.append(hexf(math.pow(unhex(p[1]), unhex(p[2]))))
            except OverflowError:
                out.append(hexf(math.inf))
        else:
            out.append(hexf(float(fns[name](unhex(p[1])))))
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "gen":
        gen(int(sys.argv[2]) if len(sys.argv) > 2 else 20000)
    else:
        oracle()
