# Feasibility on the 16 GB host

Four range probes failed validation. One reader staged 2,205,206,082 body bytes in 4,426.11 active seconds including 1,080,080,476 incomplete bytes. Two timed batches exclude the local review gap. Wall interval from the first repository check to the final identity review was approximately 77 minutes (20:02 to 21:19 Dubai, 13 December 2026). No retries. Counts exclude headers, rejected response buffering, wire overhead, documentation and CI. No exact wire total. Disk free went from 42,923,266,048 to 40,456,024,064 bytes. New staged sources including the partial total 2.054 GiB. Final offline pass took 6.09 seconds with process peak working set 178,454,528 bytes. No whole-session memory peak was measured.

Final local Uproot requests across three files were 3,319,681 bytes for headers, schema and production metadata and 1,072,060 for identity. These costs cannot predict remote physics ranges. With the observed route budget full-file transfer even for one selected window. The first 40 listed files total 28,311,503,498 bytes before replacing failures or pooling windows. At 0.498 MB/s gross this takes about 15.8 hours without further losses. The prior 37.5 GB scenario takes 20.9 hours. Neither is a bound. Effective useful throughput was lower. Release-average proportional payload equivalents of 6.95 and 1.39 GB exclude whole-file amplification.

Design | Windows | Serial evaluation | Pilot-density artifacts | Combined with 28.31 GB transfer
---|---:|---:|---:|---:
Primary | 1000 | 11.09 h | 0.762 GB | 26.9 h
Alternative | 200 | 2.22 h | 0.152 GB | 18.0 h

Both need 40 clusters. Reducing windows need not reduce transfer. The current all-input cache cannot accommodate either scenario. Require tested rotating staging with global identity tracking or a demonstrated smaller footprint. Retain 12 GiB cache, 12 GiB free reserve, 2 GiB temporary, 5 GiB artifacts, 6 GiB aggregate worker budget and the [existing limits](E2_4_2_A_RESOURCE_PLAN.md). Large hashes, variable CPU cost, retries and failed staging could exhaust the deadline. No paid services.
