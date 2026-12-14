# PhysCompress Studio 1.0.0

## Start on Windows 11 x64

Use the per-user installer or extract the complete portable ZIP to a writable local directory. Run PhysCompressStudio.exe next to its _internal folder. Leave all bundled files together. No Python, compiler, WSL, Lean, administrator rights, account or network connection is needed for local work. The software is unsigned. Check its SHA-256 before use. Close the application before uninstalling or moving it.

### Five-minute offline demonstration

1. Start Studio. Press F1 for Help and About. Click **Try offline demo**. Wait for the source inspection to complete.
2. Open Compression. Leave 96 events, all four collections, Physics certified and 1%. Choose a new output path with Save as. Click **Compress and verify**.
3. Read Overview. The complete selected-record serialization is the raw denominator. A negative saving means growth. Save JSON, SUMMARY (CSV) or HTML from the current MW42 result.
4. In Decompression click **Decode and check**. Double-click a row. Export Selected JSON or Selected ROOT to a new path, including the extension. These are reconstructed selected records. The source file is unnecessary for decoding.
5. With the same source and output selected, open Verification and click **Audit against source**. Then open Physics Analysis and click Analyze. Compare distributions, differences, absolute or relative error and the decision table. Export PNG or SVG and Chart CSV.
6. In Benchmarks select Current session and Run matched comparison. The first row supplies the comparison denominator. Historical tables have different scopes.

![Overview](../results/e4/screenshots/01.png)

## Work with local sources

Open Datasets or press Ctrl+O. Add files, drop local files or add a folder of ROOT and JSON files. Select a queued name and click Inspect to refresh. Inspect reads the source digest, tree and branch declarations, UUID and release evidence. Missing fields are unsupported. A complete schema with unresolved provenance permits only exact selected-record storage. Never substitute an arbitrary ROOT file for PHYSLITE.

The CERN catalog lists indexed locations for ATLAS collision records 80000 (2015) and 80001 (2016). Search by run or file UUID. Select a row, review size and destination, then confirm HTTPS transfer. Open cache shows downloaded files. Manage files manually after jobs finish. If HTTPS fails, use a CERN Open Data download or an optional XRootD client with the exact listed URI and open the resulting file locally. No remote service is used for compression.

![Inspection](../results/e4/screenshots/02.png)

## Select a scope

Enter the zero-based start and number of events, or select All remaining events. Set the maximum window in Settings (1 through 1,000 events). Events remain intact. Only enabled electron, muon, photon and jet groups, identities and required soft MET fields are kept. All other events, ROOT structure, calibration context and unselected branches are excluded. Keep originals.

* Lossless rows and byte shuffle recover exact selected native words. Use these when exact cuts or unverified source semantics matter.
* Physics certified runs the signed MXB1 encoder and an independent audit. Choose 0.01%, 0.1%, 0.5%, 1% or 5%. The bound covers specified pair and universal subset quantities under the stored-field interpretation. It does not guarantee every observable or selection. Exact escapes remain in the output.
* Canonical JSON uses GeV q, x, y, mu rows, for example {"unit":"GeV","events":[[[2,0,0,1]]]}. Select a canonical PX5 or PHYC profile and explicit range of at most 1,000 entries. Use a .pcs destination. These are legacy workflows with different accounting. CSV, arbitrary ROOT, Parquet and HDF5 are unsupported.

Queue all listed sources uses the same settings on every file and numbered destinations. Inspect each first. Choose a new location for a new run. Existing outputs are protected. Use Jobs to load completed MW42 measurements or open their folders.

![Compression](../results/e4/screenshots/03.png)

## Reading outputs

MW42 integrity checking validates frames and decodes entries. Only the matching source establishes source-relative physical correctness. The independent audit checks the identified event and collection boundaries, native mass words, coordinates, pairs, signed and causal certificates where applicable. Unknown or undefined quantities do not gain a certificate from a checksum. The coverage and errors tables show the available counters. The first 100 MW42 events are a preview. Full export rereads the stream and checks the output. Selected ROOT contains a Selected tree with ordered pt, eta, phi and mass vectors, group counts, identities and record_json for full detail. MeV and radians apply, with eta dimensionless. MET hex contains the source bytes. Lossy rows are reconstructed, while mass and escaped words follow the declared source conventions.

Legacy PCS1, AT1, MXB1, PHYC v4 and PX5 profiles accepted by the built-in readers support JSON output. For bare legacy records supply the original scope and tolerance. Choose Legacy canonical for canonical JSON, Audit against source for ROOT. Only use trusted local data. Unknown versions or corrupt streams can fail in Jobs.

![Decode](../results/e4/screenshots/04.png)
![Verify](../results/e4/screenshots/05.png)

## Analysis and performance

Strict MW42 analysis accepts outputs up to 1,000 events. For larger jobs create a separate fixed-range analysis output. Undefined quantities are omitted from plots. Relative plots exclude zero references. Pair and leading-object combinations use collection order. Inspect entry and exit counts even when totals agree. Current benchmarks include complete verified storage. External research libraries are outside this build.

![Analysis](../results/e4/screenshots/06.png)
![Benchmarks](../results/e4/screenshots/07.png)

## Recovery and settings

Start with one job, four native threads and a 1,536 MiB process target. Guards are sampled, not OS quotas. Leave room for source, temporary windows, assembled output and export. Use local NTFS paths supporting hard links. If a job fails, read Jobs, free space or close other jobs and Retry / resume with the same request. Complete matching windows are verified again before use. Changed scope, output, source or window size starts a separate job. Cancellation takes effect at a checkpoint. Keep partial work in the configured temp folder until recovery is complete. Close all jobs before manually removing abandoned pc- directories. Use one application instance per profile.

Save preferences in Settings. Restore defaults populates the form, then Save applies those choices. Profile data and local paths remain in .physcompress-v1 in the user home. Uninstalling the application leaves user data intact.

![Jobs](../results/e4/screenshots/08.png)
![Settings](../results/e4/screenshots/09.png)
![Help](../results/e4/screenshots/10.png)
