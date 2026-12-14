# Raw reference and complete output

A is the physical input file size on disk. B is the sum of selected native particle words. C is the complete raw selected serialization. D is the final measured file length. Report C / D, C minus D and 100 times (1 minus D / C). Negative savings are retained. A comparator uses its own complete size in place of C. MB and GB divide by powers of 1000. MiB and GiB divide by powers of 1024. The full source is never the denominator.

## raw-v1

Use [serialize](../studio/accounting.py). The reference consists of one uncompressed MW42 frame per selected window with method raw-v1. The same window and selection yield identical reference bytes across release profiles. Studio includes version, SHA-256, policy, start, count, total and collection mask. The registered B supplement uses the exact historical window identity object (including record, file, cluster and stratum) plus method. The 12-byte prefix contains magic and two little-endian uint32 lengths. Sorted compact ASCII JSON precedes the raw binary body and a 32-byte SHA-256 trailer.

Each event starts with 32 bytes encoded as little-endian IIIQ4HI. Entry, run, luminosity block, event number, four object counts and auxiliary byte count precede the original auxiliary bytes. Soft MET contains a uint32 count, then three Float32 values, uint64 source, uint16 UTF-8 byte length and name per term. Native words follow by electron, muon, photon and jet order, then ordinal. Float32 pt, eta and phi are followed by mass except for muons, whose accessor mass is derived. Neither padding nor derived double values are added. B counts these particle words only. The frame is actually constructed before counting.

For canonical JSON the independent canonical-raw-v1 frame binds source digest, starting entry, count and GeV unit. Each event has a uint32 count and the existing canonical four binary64 coordinates per object. No ROOT Float32 input is converted into this reference. The actual PCS1 output remains unchanged.

The raw comparator is an explicit serialization choice. It is distinct from original compressed ROOT storage and the strongest lossless control. If an optional comparator did not run the application has no measured comparison for it.
