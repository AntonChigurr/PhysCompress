# E1.0 architecture and binary format

## Canonical inputs and acceptance

Inputs are JSON arrays of events, each an array of `[q,x,y]` triples. JSON numbers are parsed as finite binary64 values, and `q` must be strictly positive. The canonical identities are the event and particle ordinal positions. The codec preserves both counts and these positions. Separate external identifier columns or arbitrary four-vectors are outside the format.

The massless chart has `E=q(1+x²+y²)/2`, `px=qx`, `py=qy` and `pz=q(1−x²−y²)/2`. The exact reference observable is `qi*qj*((xi−xj)²+(yi−yj)²)`. The independent verifier converts finite binary64 coordinates to exact rational numbers and checks every unordered distinct pair by cross-multiplication against the rational tolerance. It also checks the exact rational energy ratio interval and angular caps. At zero reference mass it requires zero reconstructed mass. Equal coordinates share the single exact rational pair evaluation. The M7.1-A massless pair-to-subset result implies the corresponding guarantee for every subset. Small-event tests independently sum exact reconstructed four-vectors.

The default caps are energy factor `101/100` and angular caps `1/1000` on both axes. The log energy error is therefore at most `log(101/100)`. Nonfinite values, nonnumeric inputs, malformed triples, and nonpositive energies are rejected. Duplicate directions and values outside the supported domains always use lossless fallback for lossy methods. Empty and singleton events retain their boundaries. Unsupported narrow separations, numerical optimizer failures, and width-limit failures can also use event-level fallback. Adaptive packed encoders increase the requested widths up to 32 and verify each actual candidate. Fixed-profile and float32 methods upgrade a failed event directly to binary64 so their lossy precision remains fixed across the dataset. The final serialized dataset is decoded separately and checked again.

## Optimizer and quantizer

The vector contains `log r, log a, log b` for each particle. SciPy SLSQP minimizes the negative coordinate sum with the analytical M7.4 Jacobian. The solver uses a halved-radius strictly feasible start, a function tolerance of `2e-10` and a 120-iteration limit. An all-feasible cap vector is optimal directly by the coordinate caps. Exact rational comparison checks whether each pair is already feasible at the cap vector for screening. The final residual check always includes every pair. The encoder reduces a numerical solver result by a small fixed margin in log space before computing widths. Nonnegative available pair multiplier estimates are used with the M7.4 box support formula. Reported gap values are floating-point diagnostics.

Quantization uses midpoint cells for `log(q),x,y` on the global domains `[-24,24],[-4,4],[-4,4]`. A width of `B` partitions an interval with half-length `s` into `2^B` cells. Each cell reconstructs at its center. The upper endpoint uses the last cell, and width zero uses the sole midpoint. The requested width is `max(0, ceil(log2(s/h)))` for radius `h`, with maximum supported width 32. Cell selection uses rational arithmetic for the binary64 transformed input, while reconstruction uses binary64 arithmetic and exponentiation. The physical acceptance test is independent of the ideal quantizer formula.

## Version 1 layout

All multibyte fields use little endian. A CRC-32 trailer contains one little-endian unsigned 32-bit checksum over everything preceding it. It detects accidental corruption. Files may be wrapped in one checksummed Zstandard frame with known content size. The reader caps decoded files at 256 MiB.

| Part | Fields |
| --- | --- |
| Packed fixed-size header | Magic `PHYC`, uint8 version, uint8 width mode, uint64 event count, uint64 particle count, three binary64 centers, three binary64 half-lengths, three uint8 width slots. |
| Packed event header | uint8 tag, uint32 particle count. Tag 0 stores lossless binary64 triples, tag 1 stores packed midpoint codes and tag 2 stores binary32 triples in `q,x,y` order. |
| Packed event width mode | Mode 0 stores three unsigned six-bit widths per particle, rounded to a byte boundary. Its file width slots are zero. Modes 1 and 2 use the three header widths for each particle, with all three equal in mode 2. |
| Packed code payload | Concatenated unsigned code fields in particle order, coordinate order `log(q), x, y`, and most-significant-bit-first order. Width zero consumes zero bits. Both width and code streams use zero padding to the next byte. |
| Canonical raw baseline | Magic `PCRW`, uint8 version, uint64 event count, uint64 particle count, followed by each uint32 event count and its binary64 triples. Same CRC trailer. |

The decoder needs only these bytes. It verifies checksums, lengths, version, tags, counts, width limits, padding, and finite positive-energy output. Inner byte accounting classifies the three file width slots as width metadata and the CRC as header. Zstandard changes the length of the whole stream, so the reported outer net delta reconciles the inner breakdown to actual on-disk bytes without assigning compressed bytes to individual sections.
