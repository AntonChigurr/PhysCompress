# E1.0 experiment protocol

The corpus has one event per category and multiplicity. NumPy PCG64 uses a separate seed sequence for each combination of split seed, multiplicity, and category. Multiplicities are 2, 4, 8, 16, 32, and 64. The development seed is 1701. Validation uses 2701 and only development-selected widths. The reserved held-out seed is 3701. The E1 generator refuses to open the held-out split.

| Category | Construction |
| --- | --- |
| Separated | Jittered equally spaced directions with radial scale sampled uniformly from 0.8 to 1.3. |
| Clustered | The separated cloud shrunk by 0.035 and translated to (0.2, −0.3). |
| Almost collinear | The second direction differs from the first by (1e−8, −2e−8). |
| Exactly collinear | The second direction equals the first with independently drawn energy. |
| Wide energy | Uniform log energies in [−16,16]. The other categories use [−2,3]. |
| Unequal sensitivity | Anisotropic scaling, with an additional pair offset by (0.008, −0.002). |
| Out of domain | One angular coordinate deliberately set to 4.5. |

The nominal separated log-energy domain is [−24,24], with half-lengths four on the two angular axes. These fixed development design bounds cover the ordinary synthetic ranges, with headroom, and intentionally exclude the out-of-domain category. Neither validation nor held-out samples set the domains. See [architecture](E1_ARCHITECTURE.md) for the coordinate caps and byte semantics.

The five exact rational tolerances are 0.01%, 0.1%, 0.5%, 1%, and 5%. The benchmark compares raw binary64, raw plus Zstandard, verified binary32, fixed common width, fixed width per axis, adaptive greedy, and convex allocation. Zstandard level 3 with a frame checksum is also applied to all lossy baselines and the convex codec. The screening ablation repeats the convex method with every row retained. The greedy allocator starts at the coordinate-cap widths and adds one bit at a time to the coordinate that most reduces the largest residual, without SLSQP. The fixed-width search in `benchmarks/e1/run.py` tunes a finite grid on development. Wrapped and unwrapped files select their own minimum-byte profile, with widths as the tie-breaker.

Each main method/tolerance measurement has one warm-up and three measured repetitions. Reported runtimes are medians. Encoding includes candidate verification, serialization, Zstandard where applicable, and file writing. Decoding includes reading the file. Independent verification is timed on the decoded file separately. A wrapped method with the same inner profile reuses the corresponding timed inner encode in each repetition and adds its own measured wrapper and file-write costs. The process peak resident memory is a cumulative operating-system high-water mark, including imports, tuning, failed candidates, and preceding trials. It is not a method-isolated allocation trace. File sizes are measured on disk, including fallback bytes. For wrapped records, per-event byte counts refer to their actual unwrapped records because one shared frame has no unique per-event byte attribution.

Per-event timings are medians from the same measured repetitions. They cover the record encoder, record decoder, and exact event verifier. Shared framing, per-file I/O, and compression of the entire Zstandard frame appear only in the aggregate timing.

Development is exploratory and used to tune the baselines. No generated events represent measured collision data.
