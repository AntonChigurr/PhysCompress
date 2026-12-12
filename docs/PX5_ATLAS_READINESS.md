# PX5 | Readiness for an external pilot

**Recommendation: retain verified v4 scalar as the reference and evaluate matched PX5 scalar alongside it in a bounded pilot.** Include PX5 fast for a predeclared close-direction stratum or as an additional comparison arm. Keep a lossless path for unsupported records. Require a separate approved adapter and protocol before any external work.

All three independent 10% targets failed. Matched PX5 scalar gave identical ordinary and mixed files and tied high-multiplicity size at 1%, using 2.737, 2.201 and 5.398 seconds respectively compared with fast's 2.809, 2.258 and 5.755. Fast had a substantial compression benefit on near events. Neither policy guarantees wrapped non-regression without an actual admissible fallback. These measurements support a feasibility study. They establish no ranking on collision data.

## Measured cost at 1%

Median standalone PX5 fast times in seconds. The last two columns follow encoding and are excluded from its timer. Generation includes internal exact checks. Selection includes packing and wrapping. Internal final verification includes decode. Component medians need not add exactly.

| Stream | Generate | Select/pack | Internal final | Total | Decode | Independent check |
|---|---:|---:|---:|---:|---:|---:|
| A | 1.6467 | .00645 | 1.1555 | 2.8089 | .0211 | 1.0861 |
| B | 1.3468 | .00520 | .9059 | 2.2583 | .0208 | .8921 |
| C | 2.7624 | .00182 | 2.9952 | 5.7553 | .0073 | 2.9870 |
| D | .5563 | .00045 | .2872 | .8458 | .0018 | .2798 |
| C+D | 3.3191 | .00225 | 3.3103 | 6.6319 | .0095 | 3.2547 |

| Stream | Events/s | Particles/s | Raw input B/s | Output B/s | Process peak through 1% calls, MiB |
|---|---:|---:|---:|---:|---:|
| A | 113.92 | 854.42 | 27804 | 7753 | 89.87 |
| B | 127.53 | 956.48 | 31126 | 7346 | 87.16 |
| C | 4.17 | 311.36 | 9984 | 2614 | 102.94 |
| D | 18.92 | 605.37 | 19471 | 2416 | 76.86 |
| C+D | 6.03 | 347.41 | 11144 | 2573 | 103.09 |

The instrumented first event per multiplicity at 1% separates nested costs. Summed over A, quantization and record construction took 3.83 ms, features .185 ms, cached acceptance 32.88 ms, final Fraction verification 36.56 ms, block packing .396 ms, and Zstandard .098 ms. On C those components took 11.80, 3.28, 902.13, 1045.78, .495 and .085 ms. These profiler samples include instrumentation overhead and are excluded from the medians. See [A profile](../results/e2_3_5/ordinary/profile.csv) and [C profile](../results/e2_3_5/high_multiplicity/profile.csv). Repeated rational pair evaluation dominates. The incremental selector is inexpensive on small events. A larger candidate set still increases verification work. Packing, wrapping and standalone decoding are comparatively small costs.

## Synthetic extrapolations only

Scale measured wall seconds and complete output bytes linearly by event count at the same multiplicity mix. A and B have equal numbers of 2,4,8,16 particles (mean 7.5). C has equal counts of 32,64,128 (mean 74.67). Each cell shows one-worker PX5 fast encode seconds / additional independent verification seconds / estimated compressed MB in decimal units. Separate decode time, event conversion, file I/O, side information and batching effects are excluded. See [all estimates](../results/e2_3_5/estimates.csv).

| Events | A-like | B-like | C-like |
|---:|---:|---:|---:|
| 1,000 | 8.78 / 3.39 / .068 | 7.84 / 3.10 / .058 | 240 / 124 / .627 |
| 10,000 | 87.8 / 33.9 / .681 | 78.4 / 31.0 / .576 | 2398 / 1245 / 6.27 |
| 100,000 | 878 / 339 / 6.81 | 784 / 310 / 5.76 | 23981 / 12446 / 62.68 |

Keep the 64-event coding block. Start with independently framed batches of up to 64 events, capped at 4,096 particles per batch initially, one worker, a 512 MiB working-set alert and a 1 GiB process budget. These are proposed operating limits with headroom over the observed maximum of 104.92 MiB. Determine actual batch peaks and framing penalties on pilot data. The current encoder materializes complete inputs and records. Chunk externally and charge boundaries, indices, schema, IDs and lossless fields. A 100,000-event file cannot fit PX5's 16-bit event count. Do not truncate events above the 256-particle limit. Route them losslessly and account for that cost.

Prioritize exact pair arithmetic and safe reuse in a future C++20 port, then candidate quantization, reconstruction and byte-compatible packing. Preserve a differential Fraction reference. Defer Zstandard changes. Before a pilot validate units, chart conversion, μ semantics, identity, non-kinematic fields, external reconstruction, fixed subsets and selection migration separately. No external data or port has been started.
