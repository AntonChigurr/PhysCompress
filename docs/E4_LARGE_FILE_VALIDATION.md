# Windows packaged streaming results

The final Windows x64 executable used the actual Qt batch queue with one concurrent job and windows of at most 1,000 events. Every listed entry in each file was ingested. All selected fields and soft MET were retained in exact rows, decoded without the input, then independently checked against the original. The aggregate below excludes the separate cancelled and resumed run and all strict subsets.

Source | ROOT bytes | Events | Complete rows | Compress and verify s | Decode s | Peak worker MiB
---|---:|---:|---:|---:|---:|---:
Development | 55,200,147 | 12,352 | 1,696,769 | 7.95 | 0.16 | 214.98
Run 309674 | 1,000,084,895 | 129,415 | 24,798,950 | 112.80 | 1.92 | 313.55
Run 300487 | 723,168,561 | 104,628 | 14,761,290 | 86.72 | 1.23 | 273.26
Run 283608 | 373,734,112 | 60,191 | 7,358,460 | 44.13 | 0.67 | 247.50
Total | 2,152,187,715 | 306,586 | 48,615,469 | 251.60 | 3.98 | 313.55 maximum

The batch contained 2,652,300 objects. The native particle payload was 41,746,300 bytes. Complete uncompressed selections measured 74,024,873 bytes. Independent source reread and verification took another 248.34 s. Timings are sums inside workers for the named stages. Source hashing and inspection before the compression stage, process startup, queue overhead and the independent audit are separate. Decode includes structural checks and preview preparation. Memory is the largest observed Windows worker working-set high-water value. It excludes Qt and separate native processes. See [batch records](../results/e4/benchmarks/batch.json) for queue durations and artifact hashes.

An existing 1.08 GB file was truncated. It was left untouched. The replacement was downloaded over XRootD from the official 80001 listing for run 309674, UUID index 8135c9a0-cd0e-4433-bb5a-8318b6cdc1c1. All 1,000,084,895 bytes were checked against indexed Adler-32 d5f470c4. The exact catalog URI is in studio/resources/catalog.gz. The three other inputs were reused locally.

The separately extracted ZIP processed the first 1,000 entries of that 1 GB file at 1% strict tolerance. [Measured evidence](../results/e4/verification/portable.json) covers 10,622 objects and 66,357 checked pairs with 1,000 physically certified events. Complete raw 272,860 bytes, output 131,663 bytes. Verified compression took 7.685 s, including 1.497 s encoding and 4.633 s audit. Independent standalone decode took 0.344 s. Separate source audit took 5.881 s. Compression worker peak was 231.38 MiB. This was an operational check on an exposed run. The full-file large batch tested exact storage only.

A real cancellation after the first window on the development file was followed by a fresh job that reused one reverified window and completed. No guard was disabled. The [job record](../results/e4/logs/packaged.json) also includes expected failures for a truncated stream, low-space guard and missing native executable.
