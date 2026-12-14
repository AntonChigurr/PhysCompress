# Reproducing the paper and distribution

Use E5 sources from the commit containing this guide. Record git rev-parse HEAD with any reproduction. Accepted scientific code is [8504beab203beff39c779bd3ee6efe9f8e26caf7](https://github.com/AntonChigurr/PhysCompress/tree/8504beab203beff39c779bd3ee6efe9f8e26caf7). The Windows review build is [8b5f122555c09575baa30ae10c228bdc703783a7](https://github.com/AntonChigurr/PhysCompress/tree/8b5f122555c09575baa30ae10c228bdc703783a7). E5 scripts are additional publication tooling.

## Offline after installation

Use a disposable checkout with LF endings. In a Python 3.14 environment install requirements-studio.txt for the application and tests. For analysis match the [research lock](../results/e2_4_2_b/manifests/plan.json) packages field including Python 3.14.4, Matplotlib 3.11.2, NumPy 2.5.4 and python-flint 0.9.0. Use the [external build guide](E3_3_REPRODUCIBILITY.md) for native libraries. From the root on Linux or WSL run

```bash
export PYTHONPATH=python:.
export QT_QPA_PLATFORM=offscreen
python -m pytest python/tests studio -q
python scripts/e5_audit.py
python scripts/e5_figures.py
python -m benchmarks.b42.reconcile
python -m benchmarks.b42.report
```

The first audit is the small offline results smoke test. It needs no CERN access. Compare paper/supplementary/audit.json and freeze.json against Git. The historical tables and statistical commands reuse the frozen seed and bootstrap. Generated PDF metadata can vary. To reproduce the manuscript use TeX Live 2026 with Latin Modern, amsmath, amsthm, amssymb, booktabs, microtype, geometry, natbib and hyperref.

```bash
cd paper
pdflatex -halt-on-error -jobname=PhysCompress main.tex
bibtex PhysCompress
pdflatex -halt-on-error -jobname=PhysCompress main.tex
pdflatex -halt-on-error -jobname=PhysCompress main.tex
```

## Replaying data

Registration 52d9276f44d7c5dd184316359e8587f37db775a2 binds plan.json SHA-256 e33ea0b3b3f83ff20ae46ea3dbfc805d7477766937ec6077ac2d0babb98988d4. The [2015](https://doi.org/10.7483/OPENDATA.ATLAS.AOQL.8TT3) and [2016](https://doi.org/10.7483/OPENDATA.ATLAS.4ZES.DJHA) records are public. The plan's files list gives record, URI, UUID, size, checksum, SHA-256, run, identity digest and starts. Use the corresponding windows unchanged. From the [XRootD environment](E2_4_2_A3_TRANSPORT.md) stage one registered URI at a time with xrdcp to a new private cache. Check size, checksum and SHA-256 before inspection. Match UUID, schema, policy and event manifest before replay. Reject mismatches. Never substitute other files.

See the [exact historical commands](E2_4_2_B_REPRODUCIBILITY.md) and [comparison configuration](../results/e3_3/manifests/config.json). Ubuntu g++ 15.2.0-16ubuntu1 built the scientific native programs. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to 1. The historical invocation was

```bash
python -m benchmarks.b42.execute 52d9276f44d7c5dd184316359e8587f37db775a2
python scripts/e5_audit.py --local
```

The first command documents a closed registration. Its deadline and tracking-ref checks intentionally prevent direct execution today. A new replication requires a separate workspace, new time budget and registration check against the archived commit. Preserve the science and windows, record any operational changes and compare the rebuilt outputs with the published per-window digests. The second command requires the original tmp/b42/outputs tree including timing repetitions. Git contains measurement records, manifests and plots, without the full ROOT sources or local containers.

## Proofs, native tests and application

With elan installed, lean-toolchain pins Lean 4.36.0-rc2 and lake-manifest.json fixes Mathlib. Run lake exe cache get then bash scripts/verify.sh /tmp/physcompress.log. Expect 198 plus 227 named statements and 797 reports. Follow [native CI](../.github/workflows/native.yml) for compiler, dependency and sanitizer flags. On Windows run scripts/build_native.ps1 then ctest --test-dir build/windows-release --output-on-failure. In the WSL external environment run python scripts/e4_optional.py. These libraries are optional.

The [distribution workflow](../.github/workflows/distribution.yml) gives the exact Windows build steps including CPython 3.14.10, pinned Boost, PyInstaller and Inno Setup. Run the workflow manually for an independent acceptance runner. The [review inventory](../results/e5/inventory.txt) describes the build environment. Hashes identify the reviewed artifacts, since rebuilds may vary. For a desktop smoke test follow the [manual](E5_USER_MANUAL.md) with the bundled demo and retain the original for source-relative verification.
