# E2.3.4 | Experimental PX5 design

[Experimental module](../python/physcompress/experimental.py). Frozen v4 code remains unchanged. PX5 uses the three-byte magic PX5, one layout and block flag, a little-endian 16-bit event count and a trailing CRC32. Zstandard level 3 carries its own checksum and size. The experimental decoder unwraps first and delegates non-PX5 input to the accepted decoder. Each event has at most 256 particles. The parser enforces stream lengths, padding, tags, assignment coverage, canonical coordinates and complete consumption.

## A and B — Slopes

Each slope uses nearest-even integer rounding after subtracting a center and scaling by 2^k. Reconstruction adds a binary64 center to the dyadic residual. Options include zero, bounding midpoint, median, first-particle anchor and midpoint snapped to 1/64. Widths are separate or tied. Grid cells use floor(8x), floor(8y). Radius assignment uses the first prior seed within .08. The minimum spanning forest cuts exact Prim edges longer than .08 using floating distance. Bounded single linkage merges sorted edges through .08 subject to a 16-member cap. Equality groups use exact direction keys. IDs follow first occurrence. A center can serve just one particle. There is no reordering. Two binary64 center words per cluster and packed group indices are charged. These are stars around centers. Additional tree levels were deferred after the metadata losses.

## C and E — Energy and allocation

Log indices use round(log₂(q)·2^k) and reconstruct by exponentiation. The compact representation shifts the index by 3·2^k. The event-offset variant instead sends floor(min log₂ q). Shared-exponent linear coding uses ceil(max log₂ q) and uniform mantissas. Predictive modes delta-code log indices against the previous index globally or per group with initial state zero. Signed integers use zigzag. All state is recoverable from the current event. Exact dense or repeated binary64 mass words and an all-zero mode preserve μ. Out-of-width fields have literal words and ordinal/axis indices. An event has a raw alternative.

The baseline proposal starts at q precision max(6,ceil(log₂(.52/ε))) and angular precision max(9,ceil(log₂(1/ε))). Increments 0,1,2,4,8,16,24 cap the q increment at six. Weighted proposals use maximum absolute pair derivatives divided by reference and tolerance, rounded up in log₂ units, with the same precision floors. A mean α below .25 also proposes the coordinate floor. Discrete refinement tries three single-axis two-bit decrements from the weighted proposal and compares complete record lengths including metadata. Proposal precision caps at 40. Integer payload widths over 32 escape. Ties keep the first accepted choice. No global optimality claim is made.

A rejection-only float test saves work. The internal cache holds exact source fractions, μ/q ratios and lazily computed pair references. Whole reconstructed events are keyed by packed binary64 bytes. An accepted prior state allows comparisons to skip pairs whose two endpoints both remain unchanged. Failures never update that state. Final acceptance always runs the original Fraction verifier on decoded output.

## D — Layout

A varint combines 4n and the mass tag. Compact scalar profiles use one additional byte with q precision 6–13 and common angular precision 9–24. The signed widths are kq+3, kx+1, ky+1 when all indices fit. Extended profiles send representation, predictor, three precisions, three widths, optional group map, origins, exponent and escape count. Each packed axis is padded to a byte. The raw tag stores all four words split across the mass and literal channels.

Row blocks concatenate records. Columns use six varint-length streams comprising metadata, masses, literals and three axes. Transforms include eighth-stride byte shuffle, transposition of byte bits into eight planes, or run-length/count coding of metadata. Repeated mass and scale bytes are visible to one file-wide Zstandard frame. Block sizes are 16, 64 and 256. Block choice adds a layout byte per block. The signed rle_delta reconciles expanded metadata with stored bytes. PT1 is a separate transform-only diagnostic wrapping an intact v4 inner file, with three magic bytes, a transform ID and CRC.

## F and G — Selection

Compare shortest record, empirical byte entropy, actual compressed block length, all five complete layouts and a complete portfolio including v4 scalar. The entropy estimate sums count times log₂(total/count). Block winners are reassembled and wrapped together. Whole-file alternatives are verified before comparison. The external guard checks both supplied files against the source and returns the shorter file unchanged. No identification surcharge is required because each format identifies itself.

Fast selection tests repeated directions, max slope span below .04 or n≥8 with a pair closer than .006. Flagged events try zero, box, radius and exact groups. Other events try zero only. The shortlist adds box for unflagged events. The oracle searches all ten origin modes with a fixed precision policy. Its scope excludes other energy and layout choices. The feature test is deterministic and can still cost quadratic time.
