# E3.1 | Measured implementation performance

Windows x64, MSVC Release, one serial workload, one warm-up and three measured calls per implementation. [Trials](../results/e3_1/benchmarks/trials.csv) record individual observations, exact maxima, complete sections and hashes. [Summary](../results/e3_1/benchmarks/summary.csv) includes minima, medians and maxima. All figures use measured rows. These are reused validation inputs. No data-dependent subsetting was used for synthetic corpora.

## Kernel medians in seconds

Corpus | Events | Points | Python verify | C++ verify | Python encode | C++ encode | Python decode | C++ decode | Shared bytes
---|---:|---:|---:|---:|---:|---:|---:|---:|---:
Ordinary |320|2400|.93445|.04921|2.52874|.13433|.02419|.001809|21778
Mixed |288|2160|.78615|.03759|1.91922|.10402|.01666|.001496|16590
High multiplicity |24|1792|5.70345|.31277|10.71517|.64598|.01171|.001478|15043
Near-collinear |16|512|.51954|.02616|1.65683|.10067|.00382|.000270|2043
ATLAS eligible |608|3434|.90724|.05061|2.48142|.14343|.03257|.002925|44536
Demo eligible |28|155|.03935|.00207|.10890|.00682|.00200|.000170|2161
Arithmetic stress |20|200|.04216|.00118|.13037|.00923|.00194|.000139|141

Standalone inputs are the canonical words only. Input bytes = 32 × point count. Both implementations use the same fast discrete selection, layout 2 and Zstandard 1.6.0. Timing excludes process startup and disk output. Each complete encoding includes generation, serialization, compression, actual decoding and internal full verification. The Python harness times the constituent reference calls including the final decode and Fraction check. A separate unchanged Python audit of every result is timed outside the encoder. Quantization is a nested native record construction timer. Preparation and pairs subdivide native verification. Medians of components need not sum. Python-specific substage splits are left blank where uninstrumented.

Across the six historical canonical scopes the observed speedups range from 17.93–20.91× for exact verification, 15.96–18.82× for complete PX5 encoding and 7.93–14.15× for decoding. All three kernel objectives were met on these inputs. High multiplicity remains dominated by pair calculations. Windows median worker peaks ranged from 112.2–117.6 MiB for Python and 5.5–6.6 MiB for the native executable including the stress case. Imports and runtime overhead contribute to the difference. These are process peaks, not pure algorithm allocations.

## Studio worker jobs

[Full job observations](../results/e3_1/benchmarks/jobs.csv) include startup, ROOT ingestion, block processing, file I/O, native subprocess calls where selected, the unchanged Python oracle, Arb audit where defined and final publication. Display rendering is excluded. The native and Python processes have separate peaks. Adding independent maxima would not measure simultaneous memory.

Scope | Method | Python s | Hybrid s | Both complete bytes
---|---|---:|---:|---:
1,000 entries | PX5 fast |19.912|22.309|132679
1,000 entries | Native shuffle |13.789|15.581|128429
64 entries | PX5 fast |3.355|3.524|9452
64 entries | Native shuffle |3.167|3.270|8969

**End-to-end acceleration was missed.** Hybrid PX5 took about 12% longer on 1,000 entries. Repeated child launches, data transfer, source reads and independent Python checks remain on the critical path. The relative contributions require further profiling. The identical reference and hybrid complete files are confirmed by SHA-256. Native shuffle used fewer bytes than PX5 on both scopes. The 1,000-entry PCS1 file includes independent block frames and cannot be compared directly with the single wrapped AT1 pilot. The original pilot figures remain unchanged.
