# Release format matrix

Input | Read or inspect | Write / export | Verification boundary
---|---|---|---
PHYSLITE CollectionTree | Typed branches, production metadata, UUID and SHA-256 | MW42 rows, shuffle or strict | Exact words for compatible schemas. Strict requires supported semantics
Built-in synthetic JSON | Pinned bundled SHA-256 only | Same MW42 methods | Synthetic units and identities only
Canonical GeV JSON | q, x, y, mu as in massive.read | PCS1 containing PX5 scalar or fast and PHYC v4 scalar or geometric | Canonical source checks, explicit range through 1,000
MW42 release v1 | Consecutive SHA-256 frames, declared total | Selected JSON and ROOT | Frame integrity, exact rows or strict source audit
Historical MW42 MI42 | Single supported strict or matched lossless frame | Selected JSON and ROOT | Needs registered policy and correct range for source audit
Historical MW42 with PCS1 | Native rows, columns, shuffle or PX5 | Selected JSON and ROOT | Structural decode, exact reference equality for lossless. No B PX5 wrapper source certificate
MXB1 historical | Accepted prefix profile | Selected JSON | Original pilot binding
PCS1, AT1 | Accepted Studio envelopes and AT1 decoders | JSON | Supply matching scope and source
PHYC v4, PX5 | Accepted bare or wrapped variants | JSON | Accepted legacy decoder and canonical constraints
E3.3 numerical wrappers and arbitrary third-party containers | Unsupported in the desktop | None | Research tooling only

Use Decompression for containers regardless of suffix. The reader checks framing and magic. No general ROOT archive, CSV, HDF5 or Parquet ingestion. Exported Selected trees and exported JSON are for analysis, not substitutes for original PHYSLITE inputs.

## Release MW42 convention

Little-endian MW42 header with unsigned 32-bit canonical JSON and body sizes, header JSON, body and binary SHA-256 of all preceding frame bytes. Each release frame repeats version 1, source digest, policy, method, enabled groups, tolerance where applicable, start, count and total stream events. Consecutive starts must cover the declared total exactly. Each frame covers 1 through 1,000 events. The original single-window reader is not a concatenated-stream reader.

Strict embeds bound MI42. Rows uses a checksum-bearing Zstandard level 3 frame of raw event records. Shuffle uses length-prefixed existing AT1 shuffled blocks. Per-frame body is limited to 32 MiB, with the original MI42 limits also in effect. Inputs should come from trusted producers. Integrity does not prove authenticity.
