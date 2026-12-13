# SZ3

The [compiled bridge](../benchmarks/e33/bridge.cpp) uses the official SZ3 3.4.0 C++ API, interpolation/Lorenzo auto-choice, OpenMP disabled for the codec. We pass contiguous 1D float arrays of pt, eta and phi per window, retaining all collection boundaries externally. Nothing is normalized to the comparison corpus. Explicit MeV and angular bounds avoid a common absolute scale for unlike fields. REL is per-array range scaling, sensitive to outliers. All three stream lengths, SZ3 headers and mandatory side records are counted.

The selected [ABS trial](../results/e3_3/benchmarks/sz-1.json) requested 5 MeV and 0.00005 for each angle. Maximum decoded absolute errors were 5 MeV, 0.0000499962 and 0.0000499971 respectively. Native size was 2,027,094 bytes. Even with these numerical bounds, 2,067 events failed common verification. The largest observed relative cross-term change was 158.60%. Native numerical accuracy does not control small invariant denominators.

The final wrapper retained 2,696 additional exact rows, included 35,710 patch bytes, produced 18 nonempty whole copies and stored 2,062,784 bytes. Maximum verified relative pair change was 0.996893%. The additional [REL trial](../results/e3_3/benchmarks/szRel-1.json) uses range factor 0.00001 and is descriptive. See [per-field observations](../results/e3_3/verification/native_errors.csv) and [results](E3_3_TABLES.md).
