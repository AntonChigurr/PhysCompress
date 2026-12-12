# E3.0 | Engineering validation

Baseline 1bfdb6afc5f5628d20a0d7c50390b50d903a1234. Windows 11 x64, Python 3.14.10, Qt for Python 6.12.1. The [guide](E3_0_BUILD_GUIDE.md) gives commands. The acceptance exercise reused the [E2.4.1 file](E2_4_1_DATA_PROVENANCE.md) and is an application demonstration only.

- Local pytest passed 235 tests including 201 previous cases and 34 Studio cases. Qt tests use offscreen behavior checks. Cases include startup, history, scopes, import, schema, all seven methods, legacy AT1, v4 and PX5, missing source integrity, corrupt files, unsupported coverage, progress, cancellation of a live worker, temporary cleanup, overwrite protection, portfolio minimum, accounting, saved settings, report and image exports.
- Pinned local Lean audit completed 6,664 jobs with 399 named results and 746 kernel reports. No Lean source changed.
- Windows desktop smoke used real Qt windows, scripted button activation and visual review. A separate Windows Qt mouse-event exercise selected entries 10–21 with block size 5. Automatic mode compared complete shuffle 2,217 bytes, scalar 2,335 and fast 2,333. It preserved 12 events and 78 objects losslessly with zero claimed physical certificates. Decode, source comparison, analysis and report export succeeded. [Portfolio report](../results/e3_0/demo/portfolio.md).
- The first PyInstaller run completed the numerical jobs but omitted the dynamically loaded SVG renderer. The build now includes that backend explicitly.

## Demonstration scope

First 64 events, all four reconstructed collections, 472 objects and 7,528 native kinematic bytes. PX5 fast with a 1% pair bound, q factor 1.01, slope caps .001. 28 events passed physical verification (491 pairs). 36 events were preserved losslessly, involving 42 negative jet mass words and six missing muon masses. No violations or lost entries. The selection tests saw no migrations in this prefix. Six mass selections were undefined. The original 1,000-event experiment still has three pt migrations.

The complete Studio PX5 output was 9,452 bytes, 5.39% above the matched native shuffle file of 8,969 bytes. This is a different scope and framing from historical E2.4.1. [Benchmark CSV](../results/e3_0/demo/benchmark.csv) contains medians after one warm-up and two measured runs. [Verification](../results/e3_0/demo/verification.json) records complete accounting, configuration and errors. [Screenshots](../results/e3_0/screenshots/) show all nine workspaces. The controls were driven programmatically on Windows. No independent human usability trial was performed.

## Packaged run

The rebuilt Windows directory executable at C:\Research\PhysCompress\dist\PhysCompressStudio\PhysCompressStudio.exe launched with a new profile and an empty working directory outside the distribution. All six queued jobs completed and the process exited with code 0. Both PNG and SVG exports succeeded. The [job journal](../results/e3_0/demo/jobs.json), compressed stream, reconstructed JSON, manifest, verification and report came from this packaged run. The release archive PhysCompressStudio-0.1.0-alpha-win64.zip is 164,457,857 bytes with SHA-256 104d786acd075a86df56b66a8b08acafa0dc16aa716304a6dc0e37af108ce2f3.
