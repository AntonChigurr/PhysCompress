# E2.4.1 | First ATLAS collision pilot

**Engineering pass for selected branches.** The [frozen protocol](E2_4_1_ATLAS_PROTOCOL.md) at b993f92561f176e2df0b3899631faedfbac1aa94 preceded compression. All sampled entries and objects survived. Source-relative coverage was 608/1,000 with lossless fallback for the remaining 392. The exact canonical verifier, native comparisons and byte reconciliation found no violations.

**Scientific finding.** At 1%, PX5 fast saved 3.48% over v4 scalar but used 5,621 bytes more than the strongest native lossless control. All combined tolerances lost to native shuffle. At .01% PX5 also exceeded v4 scalar by 26 bytes. No additional geometric savings appeared. Three events crossed the pt threshold. These measurements support integration feasibility only.

Method at 1% | Complete bytes | Encode s | PX5 fast saving
---|---:|---:|---:
Native rows bare | 221260 | included in row path | 41.17%
Rows Zstd | 131994 | .0057 | 1.39%
Columns Zstd | 130188 | .0051 | .022%
Shuffle Zstd | 124539 | .0063 | −4.51%
Canonical Zstd | 186952 | .0102 | 30.38%
v4 scalar | 134859 | 11.610 | 3.48%
v4 geometric | 134938 | 21.531 | 3.54%
PX5 scalar | 130160 | 2.383 | 0
PX5 fast | 130160 | 2.380 | 0

Tolerance | v4 scalar | v4 geometric | Both PX5
---|---:|---:|---:
.01% | 139029 | 138942 | 139055
.1% | 137167 | 137263 | 134393
.5% | 135443 | 135497 | 131580
1% | 134859 | 134938 | 130160
5% | 134089 | 134129 | 128299

## Accounting

[Summary](../results/e2_4_1/research_pilot/summary.csv) records each complete stream. denom is reciprocal tolerance. Native rows contain 107,024 kinematic bytes plus 36,000 identity and counts, 73,000 auxiliary, 192 block and 5,044 format bytes. PX5 fast at 1% starts with 19,023 coordinates and literals, 27,416 mass, 5,960 codec metadata, 36,000 identity, 73,000 auxiliary, 368 block, 52,080 fallback and 5,204 format bytes. Total 219,051. Wrapping changes this by −88,891. AT1 charges 40 global header bytes, CRC32, 5 format bytes per event and 12 per block plus inner codec frames. One level-3 Zstandard frame includes checksum and content size. No external dictionary. Individual compressed shares cannot be inferred from joint wrapping.

The native ratio is 107024/130160 = .82225. The eligible binary64 numerator alone is 109,888 (.84425 in canonical_ratio). [Comparisons](../results/e2_4_1/research_pilot/comparisons.csv) add 52,080 mandatory native fallback bytes for a mixed input ratio of 1.24438. Neither numerator represents the whole ROOT file.

## Geometry and projections

At 1%, 600 events chose zero/log and eight empty events used raw. Of 956 ordinary events 575 were eligible. Of 17 close events nine were eligible. Another 27 had fewer than two objects. The 628 events spanning multiple nonempty collections included 365 eligible. Every multiplicity and separation stratum tied. [Geometry](../results/e2_4_1/research_pilot/geometry.csv) reports min/median distances and slopes, max/min energies and positive masses, and mean fractions of the three cross terms in order. Undefined fields are blank. [Strata](../results/e2_4_1/research_pilot/strata.csv) exclude shared overhead from event costs. [Direct comparison](../results/e2_4_1/research_pilot/matched.csv) found identical inner bodies apart from method and CRC.

PX5 fast versus smallest native projection in bytes, with full identity and MET charged each time

Projection | PX5 | Native | Interpretation
---|---:|---:|---
Electrons | 30457 | 29853 | 54 objects
Muons | 30742 | 30274 | All muons lossless
Photons | 38481 | 41381 | 7.01% smaller, one wrapped byte below matched scalar due to framing
Jets | 115604 | 111029 | 347 fallback events

[Provenance](E2_4_1_DATA_PROVENANCE.md) · [Semantics](E2_4_1_SOURCE_SEMANTICS.md) · [Conversion](E2_4_1_CONVERSION_AUDIT.md) · [Validation](E2_4_1_PHYSICAL_VALIDATION.md) · [Performance](E2_4_1_PERFORMANCE.md) · [Limits](E2_4_1_LIMITATIONS.md) · [Reproduction](E2_4_1_REPRODUCIBILITY.md) · [Studio proposal](E2_4_1_APPLICATION_READINESS.md) · [14 figures and data](../results/e2_4_1/figures/)
