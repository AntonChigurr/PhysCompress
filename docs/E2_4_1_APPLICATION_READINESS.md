# Studio Alpha interface proposal

Keep all UI state outside scientific modules. A worker owns source handles, numerical context and temporary files. Use immutable job specifications and pass structured results to the desktop process.

Operation | Proposed contract | Existing implementation to reuse
---|---|---
Import | Local path or CERN record to verified manifest | benchmarks/atlas/fetch.py
Inspect | Manifest to tree inventory, types, units, missing fields and sample counts | atlas.ingest
Configure | Validated selection, scope, tolerance, method and resource budget | verify_massive.Guarantees and atlas.container.METHODS
Stream | Ordered event batches and source digest to temporary frames | ingest.research with future entry windows, conversion.project, container.batches and encode
Progress | Emit stage, completed entries, objects, fallback causes, bytes and elapsed time after each batch | pilot counters
Cancel | Worker checks token between blocks and before publication, closes handles and marks partial results incomplete | New orchestration needed
Decode | Frame to ordered native or canonical records with provenance | container.decode and conversion.export
Verify | Matching original source to exact verdict, external coverage and fallback log | container.reconcile, verify_massive, conversion.external
Compare | Matched rows to errors, bins and migration counts | benchmarks/atlas/observables.py
Export | Publish complete streams, manifest, CSV and plots after success | report.py and load.save

Extract script entry points from benchmark-specific paths before reuse. The source is required to verify relative errors. Distinguish unsupported rows from passes in every view. No GUI or port is implemented here.
