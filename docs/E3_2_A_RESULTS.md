# E3.2-A | Verified application acceleration

The four-lane persistent hybrid completed 1,000 entries in **3.878 s** versus Python **11.597 s** and original hybrid **12.657 s** on the same machine. This is 2.99× versus matched Python. The uninstrumented Studio worker independently recorded **3.923 s**, below the historical 9.956 s target. The original E3.1 medians of 19.912 and 22.309 s remain historical. The change in machine timings is substantial.

## Ablation

Median seconds, one warm-up excluded, three measured runs. The [full table](../results/e3_2_a/ablation/jobs.csv) includes min, max, sample standard deviation, rates and nested timers.

Configuration | 1,000 | 64 | 1,000 peak MiB | Python CPU s
---|---:|---:|---:|---:
Python |11.597|2.138|173.31|10.81
One-shot hybrid |12.657|2.256|173.22|9.97
Persistent JSON |10.797|2.234|173.79|9.86
Persistent binary |10.576|2.149|173.90|9.64
Streamed source |4.099|1.914|133.41|3.20
Compact comparison |3.975|1.946|133.12|3.19
Combined one lane repeat |3.975|1.967|133.42|3.08
Two lanes |3.985|1.969|133.23|3.16
Four lanes |3.878|2.008|133.55|3.11
Eight lanes |3.959|1.996|133.32|3.25
One lane + source prefetch |3.957|2.017|134.33|3.19

The four-lane range was 3.857–3.988 s (sample SD 0.070 s), 257.9 events/s and 1,730.2 objects/s. The [profiling report](E3_2_A_PROFILING.md) identifies record assembly and repeated work as the largest opportunities. Imports and independent audits now dominate. The 64-entry demo improved by 6% on matched runs. [Uninstrumented confirmation](../results/e3_2_a/logs/) gave a 1.933 s demo median.

High multiplicity exact verification improved from 164.04 to 47.09 ms at four lanes (3.48×) and 32.95 ms at eight (4.98×). Serial compact alone did not double performance. Two lanes did not improve whole-job latency and doubling from four to eight was unhelpful for Studio. Prefetch gave no convincing gain. The [SIMD probe](E3_2_A_PARALLEL_EXECUTION.md) stayed isolated. [Interval filtering](E3_2_A_CERTIFIED_INTERVALS.md) remained disabled. All numerical targets were met by the combined implementation in this experiment.

## Parity and acceptance evidence

The 88 profiled jobs, eight application confirmations and 68 standalone measurements include warm-ups. The 7 historical corpus scopes cover ordinary, mixed, high multiplicity, near sensitivity, eligible pilot and demo, and arithmetic stress. All standalone outputs matched historical hashes and passed Fraction and exact-maximum checks. Eligible source inputs also passed Arb. The 44 profiled jobs per Studio scope matched all error fields, fallback reasons, bytes and hashes. Each native path verified the decoded canonical payload. The original Python control remains unchanged and its identical files share that native verification by SHA-256. Reused inputs do not constitute independent new scientific evidence.

Scope | Objects | Eligible | Lossless | Pairs | Bytes | SHA-256
---|---:|---:|---:|---:|---:|---
1,000 |6709|608|392|11089|132679|baf6502d0eaabbabf8e3a52ad6900dd0574c9ed2b87d1604176f91ca6fea04c5
64 |472|28|36|491|9452|1439f387c3de37dd3e41800de9d6782da5409567b2efcf231a6f13b23ac969ca

Zero measured canonical mass-word differences or physical violations. Maximum reported pilot source-relative pair error was 0.009994818361598639. All 459 negative jet words and 80 muon cases retain the accepted whole-event fallback policy. Fallback bytes and identities are checked independently without asserting physical coverage.

Local checks passed 235 Python tests, seven CTest groups each on Windows Release, Linux Release and Linux sanitizers, 34 golden files and 39 original source hashes. Additional [worker checks](../cpp/tests/worker32.py) include full pilot record equality and cancellation. Lean audited 404 named theorems (399 preserved plus five), 751 kernel reports and 6,666 build jobs.

[Reproduce](E3_2_A_REPRODUCIBILITY.md) · [Figures](../results/e3_2_a/figures/) · [Studio](E3_2_A_STUDIO_INTEGRATION.md) · [Limitations](E3_2_A_LIMITATIONS.md) · [E3.2-B specification only](E3_2_B_FALLBACK_THEORY_PLAN.md)
