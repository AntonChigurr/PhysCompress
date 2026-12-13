# Native CLI | protocol 1

Run physcompress COMMAND INPUT OUTPUT OPTIONS. Paths are positional. OPTIONS is one JSON argument. stdout is one JSON reply with protocol, id and code. Optional progress records go to stderr. No source is needed to decode. Inspection and decoding carry no independent verification success flag.

```bash
pc=build/linux-release/physcompress
$pc version
$pc capabilities
$pc compress events.json sample.px5 '{"id":"job1","protocol":1,"style":"fast","epsilon":"1/100","factor":"101/100","slope":"1/1000"}'
$pc decompress sample.px5 decoded.json
$pc verify events.json sample.px5
$pc inspect sample.px5
$pc account sample.px5
$pc benchmark events.json
$pc golden
```

Input follows the canonical GeV JSON profile, e.g. `{"unit":"GeV","events":[[],[[1,0,0,0],[2,0,1,1]]]}`. Use decimal floating tokens for large binary64 values and −0.0 for signed zero. Integer tokens above 2⁵³−1 are rejected. Decoded words are per-event hex strings of consecutive little-endian binary64 q,x,y,μ tuples. Masks use 3×ordinal+axis. Identity records hold native and auxiliary hex fields. Empty canonical arrays on a fallback row are placeholders. The identity flags and counts are authoritative.

Styles fast and scalar emit PX5. Styles native, columns and shuffle require a protocol-1 object with source (64 hex characters) and rows containing entry, run, lumi, event, counts, aux and native. The last two fields use lowercase hex. See the adapter in [native.py](../studio/native.py). For AT1 canonical-only verification the adapter explicitly supplies atlas_canonical=true and a corresponding canonical event array with empty placeholders for lossless rows. This path reports coverage and rejects an entirely lossless comparison. Always use the external Studio auditor for original-source claims.

Options include progress=true, a cancellation sentinel path named cancel and id for correlation. Use positive rational strings, epsilon up to 1/20, q factor at most 101/100 and common slope cap up to 1/1000. benchmark encodes and checks without publication. account and inspect return the same parsed ledger. Use new destinations on a hard-link capable filesystem. Test commands run from the repository root.

Exit codes are 0 success, 2 invalid input, 3 unsupported, 4 physical mismatch, 5 resource limit, 6 cancellation and 7 internal failure. Failures carry a structured error. Timing fields are nested measurements. Candidate generation includes quantization. Verification includes preparation and pairs.

## E3.2-A optional service

Use physcompress serve for the [version 2 framed protocol](E3_2_A_BINARY_PROTOCOL.md). [Worker lifecycle](E3_2_A_PERSISTENT_WORKER.md) and [arithmetic options](E3_2_A_ARITHMETIC_OPTIMIZATION.md) describe the additional paths. The original CLI remains available.
