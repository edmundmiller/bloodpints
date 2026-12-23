# Third-party notices

bloodpints is GPL-3.0 (see LICENSE). It reimplements, transcribes or links the
following.

| component | where | license |
|---|---|---|
| PINTS (pypints 1.1.13), Li Yao and colleagues | the program as a whole, help text | GPL |
| RustQC Blood rewrite, Edmund Miller | `vendor/bloodqc/` | GPL-3.0-or-later |
| glibc 2.37 libm | `math/libm.blood`, `math/fdlibm.blood` | LGPL-2.1-or-later, used here under GPL-3.0 |
| ARM optimized-routines (via glibc) | `math/libm.blood`, `math/libm_tables.blood` | MIT |
| FDLIBM (via glibc) | `math/fdlibm.blood` | FDLIBM notice below |
| SciPy 1.14.1 and Cephes | `math/cephes.blood`, `math/cephes_tables.blood` | BSD-3-Clause |
| NumPy | `math/numpy.blood` | BSD-3-Clause |
| pandas float parser | `math/pyformat.blood` | BSD-3-Clause |
| statsmodels p-value adjustment | `calling/filtering.blood` | BSD-3-Clause |
| libstdc++ `std::sort` order | `calling/bedsort.blood` | GPL-3.0 with GCC Runtime Library Exception |
| Blood standard library and runtime | linked into the binary | MIT |

## BSD-3-Clause

- SciPy: Copyright (c) 2001-2002 Enthought, Inc.; 2003 onwards, SciPy Developers.
- Cephes: Copyright 1985, 1987, 1989, 1992, 2000 by Stephen L. Moshier.
- NumPy: Copyright (c) 2005 onwards, NumPy Developers.
- pandas: Copyright (c) 2008 onwards, AQR Capital Management, Lambda Foundry and
  PyData Development Team.
- statsmodels: Copyright (C) 2006 Jonathan E. Taylor; (c) 2006 onwards, SciPy and
  statsmodels Developers.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.
3. Neither the name of the copyright holder nor the names of its contributors
   may be used to endorse or promote products derived from this software without
   specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## MIT

- ARM optimized-routines: Copyright (c) 2018 onwards, Arm Limited.
- Blood: Copyright (c) 2026 Anomaly. Its own third-party notices ship with the
  toolchain, <https://github.com/anomalyco/blood>.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## FDLIBM

Copyright (C) 1993 by Sun Microsystems, Inc. All rights reserved.

Developed at SunPro, a Sun Microsystems, Inc. business. Permission to use, copy,
modify, and distribute this software is freely granted, provided that this
notice is preserved.
