# PhysCompress

PhysCompress compresses selected reconstructed particle records and checks signed invariant mass squared for every subset under a versioned source policy. Exact storage is available when lossy compression is inappropriate.

**Studio 1.0.0 for Windows x64 is awaiting owner approval.** [Review notes](RELEASE_NOTES.md) · [User manual](docs/E5_USER_MANUAL.md) · [Russian quick start](docs/E5_QUICK_START_RU.md) · [Windows checks](docs/E5_CLEAN_WINDOWS_TEST.md)

[Read the paper](paper/PhysCompress.pdf) · [Mathematical appendix](paper/appendices/proofs.tex) · [Lean sources](PhysCompress/) · [Scientific audit](docs/E5_SCIENTIFIC_AUDIT.md) · [Reproduction guide](docs/E5_REPRODUCIBILITY.md) · [Figures and data](paper/figures/)

## Install and try the offline example

The reviewed binaries are unsigned and excluded from Git. With the review package, compare Get-FileHash against [SHA256SUMS](results/e5/SHA256SUMS.txt). Run the per-user installer or extract the whole ZIP and launch PhysCompressStudio.exe. Choose **F1 → Try offline demo → Compression → Compress and verify**. Check Overview for complete bytes. Decode the file, then compare against the original in Verification.

| Input or output | Supported scope |
|---|---|
| PHYSLITE ROOT | Selected fields only, strict mode requires admitted semantics |
| MW42 | Exact or verified strict records, decoding, audit and selected JSON or ROOT export |
| Canonical JSON | Legacy PX5 and PHYC profiles with separate accounting |
| Arbitrary ROOT, CSV, Parquet, HDF5 | Unsupported as general desktop inputs |

External codecs are research benchmarks outside the desktop application. For scientific use cite Murad Abdullayev, PhysCompress 1.0.0, the exact commit and configuration using [CITATION.cff](CITATION.cff). The project uses the [MIT license](LICENSE). Bundled components carry separate notices.


![Studio overview](results/e4/screenshots/01.png)

[Recovered B accounting](docs/E4_HISTORICAL_RAW_SIZE_ACCOUNTING.md) measured 50,601,872 raw selected-record bytes across the original 200,000 events. MXB1 used 24,315,658 complete bytes, a **51.95% reduction** (2.0810 times compression). The 4,339,422,243 bytes of complete input ROOT files are excluded from that denominator. Source-relative certification does not guarantee unchanged cuts.

**[E2.4.2-B results](docs/E2_4_2_B_RESULTS.md)** | [Protocol](docs/E2_4_2_B_FINAL_PROTOCOL.md) | [Evidence](results/e2_4_2_b/) | [Scope](docs/E2_4_2_B_LIMITATIONS.md)

On 200,000 registered ATLAS events across 40 guarded run blocks, MXB1 saved 25.14% against the strongest original lossless control and reduced whole-event fallback by 97.79%. Both lower bounds passed under the registered dependence assumptions. The verified Athena wrapper used more bytes and changed fewer decisions (3 versus 275). These are selected-record results at 1%.

**[E3.3 external benchmark](docs/E3_3_RESULTS.md)** | [All measurements](docs/E3_3_TABLES.md) | [Rate curves](results/e3_3/figures/05-tolerance.png) | [Reproduce](docs/E3_3_REPRODUCIBILITY.md)

On the reused two-run ATLAS corpus, strict MXB1 at 1% stored 20,000 selected events in 1,923,971 bytes. This was 16.16% smaller than the strongest common-container lossless encoding. The verified Athena-based wrapper was smaller at 0.01% and 0.1%. The later E2.4.2-B study uses a separate 200,000-event sample.

[ATLAS collision pilot](docs/E2_4_1_RESULTS.md) | [Reproduction](docs/E2_4_1_REPRODUCIBILITY.md) | [Figures](results/e2_4_1/figures/)

PhysCompress studies mathematical certificates for preserving observables under compression of relativistic particle data. The current observable is the squared invariant mass of a finite subset of particles.

Given two events indexed by the same finite set, the goal is to bound the change in the Minkowski square of the total four-momentum for every subset. The conditions use the original and reconstructed Gram entries, exact preservation of individual mass shells, and, when needed, a finite absolute-error budget shared across all subsets.

## Developer launch and historical Studio documentation

For the current desktop, build the Windows native release first. From a checkout with CPython 3.14.10 in PowerShell

```powershell
py -3.14 -m venv .venv
.venv/Scripts/python -m pip install -r requirements-studio.txt
.\scripts\run_studio.ps1
```

Historical alpha [user guide](docs/E3_0_USER_GUIDE.md) | [Windows build](docs/E3_0_BUILD_GUIDE.md) | [Screenshots](results/e3_0/screenshots/) | [Test report](docs/E3_0_TEST_REPORT.md) | [Architecture](docs/E3_0_STUDIO_ARCHITECTURE.md) | [Limits](docs/E3_0_LIMITATIONS.md)

## Verified foundations

The Lean 4 formalization covers Minkowski geometry, the massless and massive light-cone chart, the null boundary ray, mass-shell preservation, and the pairwise identities. It derives the subset Gram expansion from the square of the summed four-momentum. It proves the massless equivalence between distinct-pair relative constraints and all-subset guarantees, the massive cross-term sufficient condition, and the mixed absolute-relative certificate.

The non-vacuity suite includes accepted and rejected reconstructions, exact accounting of ordered-pair allowances, and a massive counterexample in which every two-particle subset meets a relative tolerance that the three-particle subset violates.

## Canonical massive and mixed codec

E2.3.2 implements the PHYC v4 Python codec for ordered GeV particles (q, x, y, μ). It preserves squared masses losslessly and verifies the decoded coordinates and cross invariants with exact fractions. The development smoke experiment covered 14 events and 343 particles. At 1% the default wrapped file used 2,581 bytes and the scalar hybrid used 3,297. The bare difference came from two near-collinear events.

[CLI and reproduction](docs/E2_3_2_REPRODUCIBILITY.md) · [Architecture](docs/E2_3_2_ARCHITECTURE.md) · [Format](docs/E2_3_2_FORMAT.md) · [Verification](docs/E2_3_2_VERIFICATION.md) · [Results](docs/E2_3_2_RESULTS.md) · [Limitations](docs/E2_3_2_LIMITATIONS.md) · [External readiness](docs/E2_3_2_ATLAS_READINESS.md)

## Independent PX5 validation

E2.3.5 missed the 10% size target on ordinary, mixed and high-multiplicity inputs. At 1% PX5 fast saved 6.82%, 5.52% and 3.72% versus v4 scalar. It passed all three runtime endpoints and both ordinary strict non-regression tests. The matched PX5 scalar tied all three wrapped sizes at 1%. Deliberately near-collinear events showed a separate 37.45% geometric saving.

[Results](docs/E2_3_5_RESULTS.md) · [Full tables](results/e2_3_5/TABLES.md) · [Protocol](docs/E2_3_5_VALIDATION_PROTOCOL.md) · [Compliance](docs/E2_3_5_PROTOCOL_COMPLIANCE.md) · [Reproduction](docs/E2_3_5_REPRODUCIBILITY.md) · [Pilot readiness](docs/PX5_ATLAS_READINESS.md)

## Experimental coding research

E2.3.4 adds an experimental PX5 codec and eight Lean proofs, bringing the total to 399 named results. On ordinary development events at 1%, the refined policy saved 19.66% versus frozen scalar and ran 9.25× faster than frozen geometric. The improved scalar control produced identical bytes.

[Development results](docs/E2_3_4_RESULTS.md) · [Reproduction](docs/E2_3_4_REPRODUCIBILITY.md) · [Semantic audit](docs/E2_3_4_SEMANTIC_AUDIT.md) · [Proposed independent protocol](docs/E2_3_5_PROPOSED_PROTOCOL.md)

## Independent massive validation

E2.3.3 passed engineering checks and two of six scientific endpoints. At 1% the default hybrid saved 6.78% on stress inputs and added two wrapped bytes on the generalization corpus. Both missed the 10% target. Excluding almost-collinear stress events left 0.71% savings. Real-data applicability remains open.

[Protocol](docs/E2_3_3_VALIDATION_PROTOCOL.md) · [Results](docs/E2_3_3_RESULTS.md) · [Compliance](docs/E2_3_3_PROTOCOL_COMPLIANCE.md) · [Performance](docs/PERFORMANCE_PROFILE.md) · [Reproduction](docs/E2_3_3_REPRODUCIBILITY.md) · [Limitations](docs/E2_3_3_LIMITATIONS.md)

## Scope and research roadmap

E2.3.1 extends the formal tree model to massive and mixed events. The 391 named Lean results include attainable massive cross extrema, a stronger subset bound, fixed-tree convex sufficient constraints and rational semantics. This phase specified the v4 format. [Theory](docs/E2_3_1_THEORY.md) · [Semantic audit](docs/E2_3_1_SEMANTIC_AUDIT.md) · [Codec specification](docs/MASSIVE_CODEC_SPECIFICATION.md) · [External semantics](docs/EXTERNAL_DATA_SEMANTICS.md)

E2.2 passed all six prespecified independent synthetic comparisons for the massless codec. [Results](docs/E2_2_RESULTS.md) · [Limitations](docs/E2_2_LIMITATIONS.md)

E2.1 verifies correlated tree-path geometry in Lean and adds verified per-event selection between scalar and tree records. The exact-real proofs cover the independent error box. The codec's independent Fraction verifier checks the final binary64 records. [Semantic audit](docs/E2_1_SEMANTIC_AUDIT.md) · [Development results](docs/E2_1_RESULTS.md) · [Frozen validation protocol](docs/E2_VALIDATION_PROTOCOL.md)

E2.0 evaluates exact dyadic angular residual trees, shared directions, local scales, and partial lossless escapes in a packed v3 Python format. On the original development corpus at 1%, the best file was 5,722 bytes with scalar scales and escapes. The best tree file was 6,136 bytes and recovered every original whole-event fallback. [Development results](docs/E2_RESULTS.md) · [Correlated theory](docs/E2_CORRELATED_THEORY.md) · [Reproduction](docs/E2_REPRODUCIBILITY.md)

E1.0-A audits discrete allocation and serialization in the CPU Python prototype. Joint rounding recovers payload bits, and version 2 lowers metadata for all methods that use it. The strongest equally equipped baseline matched or beat PhysCompress at every development tolerance. [Audit results](docs/E1_A_RESULTS.md) · [Reproduction commands](docs/E1_A_REPRODUCIBILITY.md)

E1.0 established the binary codec, standalone decoder, and independent exact verifier. [Original measured results](docs/E1_RESULTS.md) · [Original reproduction commands](docs/E1_REPRODUCIBILITY.md)

The Lean foundations prove that for separated massless directions, the exact convex physical allocation problem has a unique optimizer under positive tolerance and finite caps. They establish pair derivatives, KKT necessity and sufficiency, and strong duality with attainment. Arbitrary nonnegative pair multipliers give an exact real-arithmetic optimality-gap bound that also certifies the rounded model bit allocation.

At most three active constraints per particle are needed in a sparse optimality certificate. The supported constraints preserve the optimal value and unique optimizer. The project also proves safe cap-based screening and worst-case irredundancy of any selected pair.

For massive particles, the mixed coordinates give convex constraints for the exact upper extremum and a separate sufficient convex constraint for the lower error. The combined massive model admits a concrete allocation excluded by the earlier termwise bound.

The proofs work over exact real numbers. The prototype uses a floating-point optimizer and independent exact acceptance tests. Its measurements apply to the configured synthetic cases and the supported invariant-mass and coordinate guarantees. A separate literature audit is required before making claims of scientific novelty. [Architecture and format](docs/E1_ARCHITECTURE.md) · [Experiment protocol](docs/E1_EXPERIMENT_PROTOCOL.md) · [Limitations](docs/E1_LIMITATIONS.md)

## Build and inspect

Install Elan and run these commands in Ubuntu, WSL, or another supported Lean environment from the repository root.

```bash
lake exe cache get
bash scripts/verify.sh /tmp/physcompress-build.log
```

The repository pins Lean and Mathlib. The default target includes all witness modules and audits every theorem constant owned by the project, including private auxiliaries. Pass `--export` to `scripts/verify.sh` after the log path to regenerate the M7.4 elaborated statement export.

- [Research log](docs/RESEARCH_LOG.md)
- [Theorem registry](docs/THEOREM_REGISTRY.md)
- [Semantic audit](docs/SEMANTIC_AUDIT.md)
- [Non-vacuity report](docs/NON_VACUITY_REPORT.md)
- [Complete elaborated statements](docs/THEOREM_STATEMENTS.txt)
- [M7.2 semantic audit](docs/M7_2_SEMANTIC_AUDIT.md)
- [M7.2 theorem statements](docs/M7_2_THEOREM_STATEMENTS.txt)
- [M7.2 proof dependencies](docs/M7_2_PROOF_DEPENDENCIES.md)
- [M7.2 fresh build and kernel audit](docs/M7_2_BUILD.log)
- [M7.3 semantic audit](docs/M7_3_SEMANTIC_AUDIT.md)
- [M7.3 theorem statements](docs/M7_3_THEOREM_STATEMENTS.txt)
- [M7.3 proof dependencies](docs/M7_3_PROOF_DEPENDENCIES.md)
- [M7.3 fresh build and kernel audit](docs/M7_3_BUILD.log)
- [M7.4 semantic audit](docs/M7_4_SEMANTIC_AUDIT.md)
- [M7.4 theorem statements](docs/M7_4_THEOREM_STATEMENTS.txt)
- [M7.4 proof dependencies](docs/M7_4_PROOF_DEPENDENCIES.md)
- [M7.4 fresh build and kernel audit](docs/M7_4_BUILD.log)

The source is available under the [MIT License](LICENSE).

## E3.1 native backend

[Build and test](docs/E3_1_REPRODUCIBILITY.md) the optional C++20 PX5 backend. [Results](docs/E3_1_RESULTS.md) include exact parity checks and the measured hybrid Studio slowdown. Python remains the default.

## E3.2-A verified application acceleration

[Results and measurements](docs/E3_2_A_RESULTS.md) · [Studio settings](docs/E3_2_A_STUDIO_INTEGRATION.md) · [Build and reproduce](docs/E3_2_A_REPRODUCIBILITY.md). The optional persistent hybrid took 3.878 s versus 11.597 s for Python on the same 1,000 entries.

## E3.2-B signed development codec

[MXB1 results](docs/E3_2_B_RESULTS.md) cover the exposed 80001 prefix. Strict files used 104,439 bytes at 1% with 39 wholly preserved nonempty events. The additional checks increased worker time. See [theory](docs/E3_2_B_SIGNED_THEORY.md), [scope](docs/E3_2_B_VERIFICATION.md) and [reproduction](docs/E3_2_B_REPRODUCIBILITY.md).

## E2.4.2-A | Development performance and validation preparation

[Results](docs/E2_4_2_A_RESULTS.md) and [reproduction](docs/E2_4_2_A_REPRODUCIBILITY.md) cover the byte-identical 104,439-byte pilot, 15.5195 to 6.6048 seconds including independent audit, and bounded six-method MW42 jobs. The [conditional validation protocol](docs/E2_4_2_VALIDATION_PROTOCOL.md) remains blocked by provenance, dependence and storage requirements. No independent sample was drawn.
