# E3.2-A measurement budget

Before timing, limit the Windows experiment to 120 Studio jobs (64 or 1,000 entries), 320 standalone corpus trials and 64 small protocol probes, with at most two hours of serial measurement. One warm-up then three measured repetitions per configuration. Use the existing 80001 file, fixed PX5 fast settings and all readback checks. No new source data. Record monotonic elapsed time from interpreter launch to exit and sample combined child working sets. Keep profiling helpers outside the production worker. Repeat failed runs only after diagnosis.

## Observed critical path

The [raw reports](../results/e3_2_a/profiling/) and [summary](../results/e3_2_a/ablation/jobs.csv) contain 88 observations across 11 configurations. Timings below are medians in seconds for 1,000 events on Windows x64. Startup includes subprocess launch to first Python timestamp. Imports include harness setup. Worker includes unassigned setup, control, report construction and cleanup. Launch measures Popen creation. Protocol 2 also times full handshake separately. Path reads include the job file. The instrumented worker calls the same Studio job function as the application. Parent wall includes shutdown and polling with a 25 ms sampling period. Independent medians need not add to a median total.

Exclusive scope | Python | E3.1 hybrid | Combined 4
---|---:|---:|---:
Interpreter start |.0451|.0481|.0461
Imports |1.3026|1.2741|1.2815
Worker remainder |.0034|.0044|.0269
Child creation |—|.3225|.0074
Python JSON writes |.0018|.0179|.0029
Python JSON reads |.0005|.0064|.0034
Temporary directory creation |.0004|.0190|.0022
Path reads |.0092|.0964|.0116
Path writes |—|.0240|—
CLI or pipe call remainder |—|1.7908|.1396
ROOT open |.0232|.0206|.0009
Branch reads |.4472|.4253|.2066
Schema and alignment |.0839|.0840|included in records and readback
Record assembly including MET |6.5937|6.4091|.0389
Projection |.1175|.1166|.0692
AT1 construction including side stream |1.3855|.0292|.0293
AT1 decoding |.0519|.0513|.0488
Fraction calls |.5071|1.0062|.9580
Arb calls |.4078|.4009|.4121
Source and file hashing |.0668|.0673|.1135
Readback and accounting remainder |.0931|.0986|.2356
PCS1 candidate remainder |.0294|.0287|.00007
Publication |.0022|.0019|.0020
**Total including other work** |**11.5971**|**12.6574**|**3.8776**

The original hybrid's five largest exclusive components were record assembly, CLI waits and processing, imports, Fraction calls and branch reads. The reference AT1 time includes Python PX5. Hybrid saves around 1.36 s there but incurs 1.79 s in the CLI remainder, 0.32 s creating children and about 0.50 s more in independent Fraction checks, plus temporary I/O. Process startup alone does not explain the slowdown. Persistent JSON reduced full time by 1.86 s. Streamed sourcing cut another 6.48 s versus persistent binary.

Under the combined pipeline, PCS1 frame assembly, one-time schema validation and per-block bookkeeping occur inside readback. The tiny candidate remainder is not the cost of all framing. The published Python CPU field excludes native children. Peak MiB is the largest simultaneously sampled sum of worker and child RSS. The sampling parent and UI are excluded. Short peaks can be missed. Shared pages may be counted twice.

## Nested scopes

Do not sum these times with the exclusive table. Full persistent handshake took 25.6 ms at four lanes. Host packing took 3.66 ms. Exchange less native execution took 17.67 ms. Native execution was 92.83 ms including 1.12 ms ingest, 23.64 ms generation, 0.11 ms serialization, 1.15 ms Zstandard wrapping, 23.52 ms decoding and 28.08 ms exact verification. Prepare and pairs are nested in verify and are reported only in serial. The one-lane combined run spent 7.29 and 49.47 ms there. In native modes the writer-side Fraction check is counted in Fraction and excluded from the AT1 remainder. The second independent readback check remains in all modes. JSON measurements in the first persistent trials include reader-thread calls while the main thread waited. Later thread trials fold those reads into pipe time. Overlap trial background reads are reflected through waits. No cross-thread stage sums are used to infer total speedup.
