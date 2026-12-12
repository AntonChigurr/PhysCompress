# PHYC version 4 implementation profile

The [accepted specification](MASSIVE_CODEC_SPECIFICATION.md) remains the wire contract. The implementation uses its original class, field and tag definitions. The following decisions resolve details that affect interoperability.

## Framing and units

The inner file has a 73-byte little-endian header with struct layout `<4sBBQQ6d3B`. It contains PHYC, version 4, zero mode, event count, particle count, centers (0,0,0), scales (24,4,4) and three zero bytes. The canonical GeV profile fixes these domains and the unit. A four-byte little-endian CRC32 covers all preceding bytes. The optional outer wrapper is one Zstandard frame at level 3 with checksum and declared content size. The reader validates lengths, checksums, domains and reserved fields. The tolerance and caps are verifier inputs.

Each event starts with `<IBBI` containing body length, class, mass tag and geometry length G. The following G bytes contain a single v3 geometry record and the rest of the body holds the mass block of length M. Body length is 6+G+M and event cost is 10+G+M. Class 0 means all null, class 1 all positive and class 2 mixed. An empty event has zero masses and one five-byte raw geometry header. Its mandatory 15 bytes are retained even with no payload.

## Mass selection

Each μ is an exact little-endian positive-zero or positive finite binary64 word. For n particles select the shortest legal block and break ties by lower numeric tag.

| Tag | Representation | Payload bytes | Additional metadata bytes |
|---|---|---:|---:|
| 0 | Implicit zeros | 0 | 0 |
| 1 | Dense | 8n | 0 |
| 2 | Positive entries in ordinal order | 8k | ceil(n/8) |
| 3 | One common positive word | 8 | 0 |
| 4 | Sorted d-word dictionary | 8d | 4 + ceil(n ceil(log₂ d)/8) |

Add two metadata bytes per event for the class and tag. Positive binary64 numerical ordering equals unsigned word ordering in this domain. Dictionary indices use zero-based positions, require every entry and reject out-of-range codes. The reader permits legal nonminimal blocks. A singleton positive value ties tags 1 and 3 and therefore uses tag 1. No predefined table or external mass information is used.

## Two bit orders

The mass bitmap and dictionary indices are packed least-significant bit first with zero high padding. Existing v3 bit strings are most-significant bit first with zero low padding. Sharing the old bit packer for the new mass fields would change the specified decoding. The implementation keeps the two conventions separate. There is no change to either contract.

The geometry begins with kind and u32 particle count. Kind 0 stores raw q,x,y triples. Kinds 1 and 2 retain v3 flags, optional direction count and map, tree parents for kind 2, then energy, x and y fields. Each includes width metadata, applicable signed scale exponents, packed midpoints and exact escapes. The reader validates parents before reconstructing in ancestor order. Relative offsets are accumulated as exact dyadic rationals. Escaped angles replace the absolute value at that vertex, including the sign of an escaped zero. Energy escapes store q directly. No optimization state is needed to decode. Legacy PCRW and PHYC v1–v3 decode with μ=+0 in the caller's declared legacy GeV convention.

## Accounting and engineering controls

The decoder totals mutually exclusive sections. Header includes CRC. Event metadata includes both outer lengths and the embedded header and flags. Mass metadata includes class, tag, dictionary counts, bitmap and index bytes. Tree and mapping are separate. Payloads split into energy codes, angular codes, literal escapes and fallback triples. Identity overhead is zero because position is canonical. Final partially used bytes belong to their containing bit strings. The padding column counts standalone padding bytes, always zero. The signed wrapper delta equals wrapped length minus inner length. No component-level wrapped attribution is made.

The two benchmark-only controls in [controls.py](../benchmarks/massive/controls.py) use a 16-byte header (SM64 or SM32, u32 event count and u64 particle count) and four-byte CRC. Raw events have a u32 count and n ordered four-word tuples. SM32 adds one geometry tag per event before the count. Tag 1 stores three binary32 values and one binary64 μ, tag 0 stores four binary64 values. Failed float32 events revert in full. Both controls pay 8n bytes of mass payload. These are comparison containers, outside the PHYC version namespace. Their independent reader uses the same outer wrapper settings.
