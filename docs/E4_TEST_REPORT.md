# Release candidate acceptance

## Actual Windows workflows

Local Windows x64 on the Ryzen 7 laptop. The packaged application ran through its Qt event loop and QProcess queue with a fresh profile, offscreen platform and Windows fonts. It used a restricted PATH without Python in the search path. This isolates settings and runtime lookup on the build machine. It does not substitute for an untouched Windows installation or interactive usability review.

Workflow | Outcome and evidence
---|---
Onboarding and offline demo | Help on first launch, 96 synthetic events and 432 objects. [Ten captures](../results/e4/screenshots/)
Inspection | Verified original pilot and independently checked [1 GB production group](../results/e4/verification/portable.json)
Lossless | All four files completed and passed exact comparison. [Batch](E4_LARGE_FILE_VALIDATION.md)
Strict at 1% | Demo, 64 development events and 1,000 real events from the extracted ZIP
Decompression | Independent of source path, including all four full batch outputs
Export | JSON and Selected ROOT written, reopened and compared. Synthetic strict outputs in packaged run, both exact modes in regression
Source verification | Matching original required. 66,357 pairs passed on the 1,000-event real-file ZIP check
Diagnostics | Actual Qt plot, migration table, SVG and chart data exported
Benchmarks | [Demo](../results/e4/benchmarks/demo.json) yielded 1,794 row, 2,029 shuffle and 2,204 strict bytes, with 10,721 raw bytes in every case. Lossless won this example
Batch and streaming | One job at a time, 1,000-event windows. [Queue results](../results/e4/logs/packaged.json)
Cancel and resume | Interrupted an actual output after a completed checkpoint, verified reuse on identical request
Corrupt input | Truncated MW42 rejected during frame checking
Low disk | Intentionally unreachable reserve rejected before compression. The disk was never filled
Native failure | Temporarily unavailable executable produced a failed job. Restoring the backend allowed a fresh retry
Legacy compatibility | [14 historical files](../results/e4/verification/historical.json) and [bare format checks](../results/e4/verification/legacy.json) decoded
Reports | JSON, CSV, HTML and graphic export in the acceptance profile
Accounting | 200 retained input digests reproduced from lossless streams. [Historical supplement](E4_HISTORICAL_RAW_SIZE_ACCOUNTING.md)
Installer | Separate per-user path, matching application hash, 14-job installed smoke run, silent uninstall, executable and registry removal. [Exit codes](../results/e4/packaging/setup-test.json)

The full run comprises 33 queue requests with three intentional failures, one deliberate cancellation and 29 successful requests. The desktop acceptance driver is studio/acceptance.py. Its configuration contains a paths array in development, large, 2016 A3 and 2015 A3 file order. For developer QA only, set PHYS_STUDIO_HOME to an unused absolute path and run the built executable with --acceptance and an absolute configuration file. An empty object runs offline smoke only. Use scripts/e4_collect.py with the full profile to generate summaries. The supported user workflow is in the [manual](E4_USER_MANUAL.md).

## Regressions

Local Windows pytest passed 326 tests including the prior 318. Seven native CTest groups and the [seven Linux sanitizer groups](../results/e4/logs/sanitizer.txt) passed. The [eight optional checks](../results/e4/logs/optional.txt) used scripts/e4_optional.py to scope the old campaign deadline to a fresh ten-minute test budget for synthetic checks only. The historical deadline itself has expired. No archived campaign or codec changed. The Windows demo stream and development stream decoded under Linux and passed the original source-relative checks for 768 and 1,930 pairs respectively. The existing Lean audit covers 425 named statements with 797 kernel reports. Release CI verifies the preserved workflows.

The original C++ executable hash and 153 accepted file hashes were checked before integration. The [freeze manifest](../results/e4/verification/frozen.json) covers the unchanged scientific sources and executable. The release changed UI orchestration, instrumentation and raw accounting. The mode-independent denominator was tested after dropping the tolerance from raw framing during pre-release review. No historical physical decision or reported benchmark was recomputed to improve results.
