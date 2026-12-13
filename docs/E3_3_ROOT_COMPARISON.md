# Selected ROOT storage

Using ROOT 6.42.00, [the writer](../benchmarks/e33/roots.py) created ordinary TTree and RNTuple files. Four scalar identity columns include source entry and run/luminosity/event. Fifteen event-vector fields contain the four ordered object collections. Five MET vectors preserve float components, uint64 source and string names. Vector lengths recover boundaries without external counts. A TObjString contains the ordered window provenance and policy identifiers. Short branch names avoid RNTuple field-name restrictions. Both writers receive the same schema and precision.

Each pass writes one file of 10,000 events per run. Pilot basket sizes were 32,000 and 256,000 bytes for TTree with AutoFlush at 32 MiB. Approximate compressed RNTuple cluster targets were 128 KiB and 16 MiB. The larger setting won each pilot pair. Every pass reopened the actual file with Uproot and checked dtype, vector lengths, float and integer bytes, strings and provenance. Complete filesystem lengths include all ROOT structures. The repeated sizes were stable.

Codec | TTree bytes | RNTuple bytes
---|---:|---:
Zstandard 3 | 3,863,508 | 2,201,809
Zlib 6 | 3,820,581 | 2,172,059
LZ4 4 | 4,760,546 | 2,300,288
LZMA 6 | 2,914,092 | 2,133,882

The smallest lossless format observation was RNTuple LZMA. Compared arithmetically, the 20 lossy MXB1 files use 209,911 fewer bytes. File count, branch organization, cluster overhead and data fidelity differ. No attribution to a specific internals change or production ATLAS storage follows. The authors of [the published ATLAS study](https://doi.org/10.1051/epjconf/202429503027) used different data paths and timing definitions. Here TTree and RNTuple timing includes Python filling and independent Uproot extraction.

The PyPI ROOT build warned about alpha packaging and Cling standard include discovery. All eight selected configurations wrote and decoded successfully despite those warnings. [Full results](E3_3_TABLES.md).
