# Performance and storage accounting

The campaign ran 01:37:28 to 02:11:15 Dubai on 14 December 2026. All 62 jobs returned success. Each principal setting used a 1,000-event warm-up and three measured full passes. The job scheduler ran up to four processes concurrently with a single numerical lane per job. The CPU was a Ryzen 7 7840HS with 16 GB system RAM. No paid or GPU resources were used. The cache contained 2,582,179,378 bytes of ROOT files plus small temporary selected records and one temporary ROOT output per writer. Free disk checks stayed above 12 GiB.

[Full timing and memory table](E3_3_TABLES.md) | [Machine-readable diagnostics](../results/e3_3/verification/measurements.csv)

Method | Candidate encode s | Final decode s | Final audit s | Verified wall s | Peak MiB
---|---:|---:|---:|---:|---:
MXB1 | 15.462 | 2.746 | 52.015 | 72.084 | 144.24
Athena | 0.062 | 0.108 | 49.786 | 106.646 | 145.46
SZ3 ABS | 0.132 | 0.104 | 50.607 | 106.784 | 146.92
ZFP accuracy | 0.066 | 0.122 | 53.395 | 108.702 | 145.63
QPET | 0.206 | 0.124 | 50.746 | 112.908 | 148.47
BOA CPU | 335.476 | 332.743 | 0.105 | 670.035 | 429.10

MXB1 recomputes internal certificates during encoding. The external encoders are fast, but the independent wrapper adds a candidate screen with local repair decisions (53.73 to 60.73 seconds) plus final serialization (0.077 to 0.222 seconds) and another independent audit. The screen includes decoded observables. Its cost is not intrinsic to the official compressors. Internal MXB1 checks overlap candidate generation and remain included in encode. Only available counters are separated in the raw internal timing maps. The MXB1 final audit decodes again. All independent audits include extra pair and observable diagnostics. Do not compare initial encode times as equivalent guarantees.

Wall times include local canonical-file preparation. Input ROOT extraction, compilation and network acquisition are excluded. Separate medians need not sum to median wall time. RSS is the per-process Linux high-water mark, including libraries and warm-up, excluding MXB1's native child. Peak comparisons among similar values should be treated cautiously. The original A3 end-to-end timing included repeated source-file checks and more methods.

## Attribution

The unchanged A3 strict file total has 1,917,254 inner bytes and 6,717 outer bytes. Matched MW42 lossless has 2,569,908 inner and 6,757 outer. Only 40 of the 652,694-byte difference is outer framing. The remaining 652,654 bytes combine representation, lossy information removal, block boundaries, metadata packing and entropy interactions. This does not isolate a causal effect of a mathematical coordinate system.

The external verified side channel costs 1,001,508 bytes per corpus before patch data. The new strongest common lossless encoding reduces the original 2,572,504-byte reference by 277,707 bytes. MXB1's remaining 370,826-byte advantage is conditional on these layouts. Over the selected ROOT units, RNTuple LZMA has a smaller lossless total still. [Byte accounting](../results/e3_3/figures/16-accounting.png) and [size/time frontier](../results/e3_3/figures/14-pareto.png).
