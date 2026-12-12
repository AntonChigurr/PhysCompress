# Reproduce E1.0-A

Use the unchanged E1.0 lock and Python 3.14.10. Run these commands from the repository root in PowerShell.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-e1.txt
$env:PYTHONPATH = "python"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
.venv/Scripts/python -m pytest python/tests -q
.venv/Scripts/python benchmarks/e1/run.py --out results/e1a/work/reproduction
.venv/Scripts/python benchmarks/e1/audit_run.py
.venv/Scripts/python benchmarks/e1/audit_reference.py
.venv/Scripts/python benchmarks/e1/audit_plots.py
.venv/Scripts/python benchmarks/e1/audit_report.py
```

Use `.venv/bin/python` and shell `export` on Linux. The CI smoke uses `python benchmarks/e1/audit_run.py --smoke --out results/e1a/work/ci`. The development corpus is unchanged, and intermediate files are ignored under `results/e1a/work`.

For a standalone round trip, supply an E1 canonical event JSON file.

```powershell
.venv/Scripts/python -m physcompress.audit_a compress event.json event.pc --method joint-v2 --epsilon 1/100 --zstd
.venv/Scripts/python -m physcompress.audit_a decompress event.pc restored.json
.venv/Scripts/python -m physcompress.audit_a verify event.json event.pc --epsilon 1/100
```

The reader opens v1, v2 and canonical raw files. The three global v2 widths are set using `--widths`. For all development v2 methods, the header uses the same frozen E1.0 `axis+zstd` profile for that tolerance. The event search covers common widths 10–32, the frozen axis profile and its deterministic neighbors defined in `audit_a.py`. It checks in order of actual record length, including metadata. Adaptive methods may also use the per-axis maxima of their width vector as a shared profile.

## Format version 2

The v2 container uses the v1 little-endian header, counts, binary64 quantizer centers and scales, CRC-32 trailer and optional single Zstandard frame. Header version is 2. Width mode 1 means global per-axis widths and mode 2 requires equal global widths. Each record begins with a uint8 tag and uint32 particle count.

| Tag | Width information |
| --- | --- |
| 0 | Original lossless binary64 triples. |
| 1 | The three global header widths. |
| 2 | Three six-bit event widths padded to three bytes. |
| 3 | Three six-bit widths per particle, with byte padding. |
| 4 | Three six-bit bases padded to three bytes, three three-bit offset field widths padded to two bytes, then one nonnegative packed offset per coordinate with byte padding. |

Tags 1–4 use v1 midpoint codes and bit ordering. Widths are 0–32. For tag 4 each resulting width is its per-axis base plus its offset. Every field required to decode and validate these types is serialized. Format choice compares actual inner record lengths.

## Timing and pairing

The unchanged seed 1701 produces 42 events and 882 particles, with the original caps and five tolerances. The held-out seed 3701 remained unopened. The previous validation smoke split is unused here. After one warm-up, each method uses the median of three runs. Whole-file encoding, optimizer work, decoding and exact verification are reported separately. Reused preparation, allocation and shared-profile work is charged to each method that uses it. Wrapping, file writing, and verification are measured for each file. The process peak RSS is a cumulative high-water mark.

The common-success comparison uses event indices packed by every factorial method. Each method writes and verifies a separate actual file on that same subset, including its own header and any Zstandard frame. The complete corpus remains the primary comparison.

[Results](E1_A_RESULTS.md) · [Limitations](E1_A_LIMITATIONS.md)
