# Proposed v4 canonical massive format

**Design only.** No v4 reader, writer, production codec or external-data evaluation is part of E2.3.1. The format below fixes a candidate contract for a later implementation and review. Current readers must continue rejecting unsupported versions.

## File and event framing

Use little-endian integers and IEEE binary64 words, with no alignment padding. Keep the v3 magic and 73-byte header layout. Set version to 4, mode to zero and the last three reserved bytes to zero. The two u64 fields are event count and total particle count. Keep the six existing binary64 domain centers and scales in their v3 order and validate them. End with the existing little-endian CRC32 over all preceding bytes. A Zstandard wrapper, if used, is a single frame containing the complete file including CRC, with content size and checksum enabled. Reject trailing bytes, extra frames, truncation, invalid lengths and inconsistent counts. Apply explicit allocation and decompression limits before reading variable data.

Each event contains the following consecutive fields.

| Field | Bytes | Meaning |
|---|---:|---|
| Body length | 4 | u32 length of everything below in this event |
| Class | 1 | 0 all massless, 1 all massive, 2 mixed |
| Mass tag | 1 | Encoding below |
| Geometry length | 4 | u32 G including the geometry record's own tag and count |
| Geometry | G | Exactly one bounded v3 inner record, with its own u8 kind and u32 n |
| Mass block | M | Exactly the remaining body bytes |

The length equation is body = 6 + G + M. Use checked arithmetic. The empty event has class 0, raw geometry count zero and implicit zero masses. Otherwise validate class after decoding. Mixed requires both positive and zero μ. Each record preserves the event boundary and addresses particles by their original ordinal 0 through n−1. A direction group maps ordinals to angular vertices only. Never share an energy or mass merely because two ordinals share a direction.

## Exact mass block

The mass field stores μ, in the square of the fixed profile energy unit. This version requires the canonical positive-zero word for μ=0. Negative zero in incoming μ must be preserved outside this profile or normalized explicitly during reference construction with a provenance entry. Reject negative, infinite and NaN values. No quantization is allowed. Every transmitted mass word must match the canonical source bits.

| Tag | M in bytes | Decoding |
|---|---:|---|
| 0 | 0 | Class 0 only. Supply n positive zeros. |
| 1 | 8n | Dense μ words in ordinal order. |
| 2 | ceil(n/8) + 8k | Bitmap of positive entries followed by k positive words in ascending ordinal order. |
| 3 | 8 | One strictly positive word repeated n times, class 1 only. |
| 4 | 4 + 8d + ceil(nw/8) | u32 d, then d distinct canonical μ words sorted by unsigned bit pattern, then n packed indices. |

For tag 4 require 1 ≤ d ≤ n, width w = ceil(log₂ d) with zero bits for d=1, zero-based indices below d and every dictionary entry used. The dictionary can contain zero. Bitmaps and indices use least-significant bit first within each byte, with ordinal zero first and unused final bits zero. A bitmap zero supplies positive zero. Reject a bitmap positive flag followed by zero. Use tag 0 for all-zero events. No implicit particle-species lookup or file-external dictionary exists. A future shared table needs a new version, explicit key mapping, exact words, validation and complete table and reference byte charges.

## Geometry and fallbacks

The embedded record retains the frozen v3 interpretation, domain checks, grouping, parent coding, scales, width tags and quantized fields. Raw kind 0 stores n ordered triples (q,x,y), G = 5 + 24n. Scalar kind 1 uses absolute angular values. Tree kind 2 stores root values and residuals relative to the parent, validates a single connected acyclic rooted tree and reconstructs ancestors before descendants. An escaped energy is an absolute q word. An escaped angular field is an absolute coordinate at its vertex, overriding the incoming residual on that axis. Descendant offsets use the restored parent. The v3 escape width is 63. Require exact source bits for every escaped field. Split a direction group or select a raw alternative if it cannot preserve all required escape values.

The full lossless fallback is raw geometry plus a lossless mass block. No second copy of μ is implicit. Whole-event fallback, partial escape and zero-mass coding are distinct counters. Preserve v1–v3 decoding and the legacy raw reader by dispatching on magic and version before interpreting v4 framing. Legacy chart records represent μ=0 only. Never reinterpret an older file as containing a massive measurement.

## Acceptance and fair comparisons

Decode independently from the complete stored file. Validate structure, counts, bitwise mass equality, escape equality, positive finite q, finite slopes, identity order, domain and profile. Compare rational q ratios and slope errors with the declared caps. Check |Ĉ−C| ≤ ε C for every distinct pair, including exact zero handling. The guarantee profile and units must be supplied identically to encoder and verifier in a frozen experiment manifest. If a future file embeds them, charge those bytes. Reject any corrupt or unverifiable stream. A numerical optimizer's status cannot certify a file.

Count 77 file bytes plus Σ(10 + G + M) for a bare file. Of those event bytes, charge the class and mass tag plus M to mass handling, eight to outer lengths and G to geometry. Break G into its record header, flags, direction mapping, parents, widths, scale metadata, packed payload, partial escapes and raw payload as applicable. Include all headers, bit padding, dictionaries, fallback events and the actual complete wrapped length. Never infer wrapped component sizes by compressing individual records independently.

Use an equally equipped scalar comparator with exactly the same canonical input, event order, grouping options, mass blocks, packing, escapes, validation, search budget, fallback access and wrapper. Both policies choose the smallest legal M with the lower tag breaking ties. The hybrid adds tree candidates to the scalar grid. Use complete inner record length and a preregistered deterministic tie order. Report complete bare and wrapped streams, counts and time separately. Compare against the same canonical four-word raw baseline and its wrapped version, including actual framing. No rate or speed claim follows from this design.
