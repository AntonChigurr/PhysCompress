# E2.4.2-B accounting supplement

This is a recovery from the existing 200,000-event study. No new scientific sampling or optimization was performed. [Recovery](../scripts/e4_recover.py) authenticated all 200 local Zstandard-19 outputs against their committed hashes. It decoded each lossless stream and reproduced every recorded input digest over the original side stream and four native group arrays. It then serialized [raw-v1](E4_COMPRESSION_ACCOUNTING.md) for each registered window and saved the individual hashes. No extra CERN transfer was needed for this accounting.

Quantity | Bytes
---|---:
Historical transfer including screen and recovery | 8,836,523,756
Forty unique ROOT files in full | 4,339,422,243
Selected particle words | 29,534,632
Event and collection headers | 6,400,000
Actual auxiliary and soft MET bytes | 14,600,000
Window framing, registration metadata and checksums | 67,240
Complete raw selected serialization | 50,601,872
MXB1 complete | 24,315,658
Absolute saving | 26,286,214
Verified Athena | 25,575,557
Verified ZFP | 25,874,330
Verified SZ3 relative | 26,092,933
Shuffle Zstandard 19 | 29,230,189
Original shuffle | 32,480,131
Matched lossless | 32,613,133
PX5 | 33,001,584
Native columns | 33,457,275
Native rows | 34,296,269

**2.08104062 times compression and 51.94711769% reduction** relative to C. Savings against the strongest measured lossless method remain 16.8132%. This result cannot be interpreted as a complete ROOT reduction.

[Summary](../results/e4/accounting/summary.json) and [windows](../results/e4/accounting/windows.csv) include measured quantities. To recompute the scientific results see [B reproduction](E2_4_2_B_REPRODUCIBILITY.md). To regenerate the supplemental raw hashes set PYTHONPATH to python and repository root and run python scripts/e4_recover.py tmp/b42/outputs with the original lossless streams. Those local streams are not committed. The published per-window byte counts can be summed without them. A later reconstruction from CERN must match the registered identities and digests and remains a replication on exposed data.
