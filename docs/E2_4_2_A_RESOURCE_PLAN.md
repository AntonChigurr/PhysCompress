# Conditional resource envelope

Windows Ryzen 7 7840HS, 8 physical cores, 16 hardware threads, 16 GB RAM. CPU only, no GPU offload or paid cloud. The [initial disk snapshot](../results/e2_4_2_a/manifests/baseline.json) showed 52,486,955,008 bytes free. A later check showed 45,660,626,944. Recheck before any future authorization.

## Transfer and storage

The two metadata releases total 49.177 TB over roughly 7.078 billion events. This is about 6.95 GB per million at the release-wide average. Random windows can require whole files, basket overlap, and repeated remote reads. The 2015 and 2016 average files occupy about 1.02 and 0.85 GB. One whole average file per cluster implies about 37.5 GB downloaded across 40 clusters. At 1,000 separate files this could approach 0.94 TB with the same mix. These are scenarios. File lengths, required files, remote basket costs and actual transfer cannot be inferred from aggregate counts. No direct remote reads are enabled. Stage and checksum whole files once if a later reviewed design allows it. At a hypothetical sustained 50 Mbit/s, 37.5 GB takes 1.67 hours and 100 GB takes 4.44 hours before overhead.

The one-window six-method total projects to 0.762 GB per million at pilot density. Allow 5 GiB artifacts including manifests and diagnostics, 2 GiB temporary space and SQLite, 12 GiB local source cache, 4 GiB per file, 12 GiB minimum free. Batch transfer ceiling 100 GB overall. Require the preflight sum of local inputs to fit 12 GiB with this driver. The one-file-per-cluster scenario already exceeds this cache. Either certify a smaller whole-file footprint or separately implement and test rotating local staging with global deduplication before admission. No hidden cache eviction or unmetered remote source is assumed.

## Cost scenarios

[One-window run](../results/e2_4_2_a/benchmarks/pilot.json) gives elapsed method seconds per 1,000 events and the included independent readback. Extrapolated serial worker-hours per million use those timings as CPU provisioning proxies. Actual CPU occupancy varies with IPC, disk and native lanes.

Method | Seconds | Readback s | Worker hours
---|---:|---:|---:
PX5 |10.81|8.17|3.00
Strict |6.10|3.65|1.69
Rows |5.33|4.79|1.48
Columns |5.09|4.38|1.41
Shuffle |5.67|5.12|1.57
Matched lossless |2.02|1.35|0.56

At pilot density this is about 9.72 worker-hours including 7.63 hours readback, or 11.09 hours of serial elapsed time with preflight and startup. Charge up to eight core-hours per elapsed hour for CPU budgeting. Larger input hashes and basket reads add cost. A 50% multiplicity increase can multiply pair work by about 2.25, with signed enumeration also sensitive to the fraction near eight. A uniform 2.25× cost scenario exceeds 24 hours even before transfer. Repeated hashing on every window can dominate the 55 MB pilot. No assurance of feasibility follows.

Sampled peak in isolated trials was 139.68 MiB. The largest single window worker plus children sampled 221,663,232 bytes. The parallel split sum of worker peaks was 403,394,560 bytes excluding parent. Limit to two processes, eight total native lanes, 1 GiB native child and 2 GiB sampled per window worker including children. Budget 6 GiB aggregate with parent and buffers. Keep a 24-hour deadline per invocation. Stop on cancel, limit breach, input mismatch, audit failure or unknown provenance. Checks are cooperative and RSS is sampled. Daily cumulative time, artifact, temporary, aggregate memory and transfer caps require external monitoring before a future campaign. No hard OS containment or transfer controller has been validated.
