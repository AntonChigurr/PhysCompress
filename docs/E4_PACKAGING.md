# Windows x64 distribution

The deliverable is PhysCompress Studio 1.0.0-rc.1. On the build workstation open C:/Research/PhysCompress/dist/release-rc1. The final candidate is in release-rc1. Earlier build directories are not release artifacts.

* PhysCompressStudio/PhysCompressStudio.exe starts the directory build.
* PhysCompressStudio-1.0.0-rc.1-x64.zip contains the portable directory. Extract it completely.
* PhysCompressStudio-1.0.0-rc.1-x64-Setup.exe installs for the current user. No elevation is needed. This installer and Studio are unsigned.
* SHA256SUMS.txt and the committed [artifact inventory](../results/e4/packaging/artifacts.json) identify these local files. Binaries are excluded from Git. No public release was created.

PyInstaller collects the Python runtime, Qt Essentials and platform plugins, plotting, Uproot and Awkward, native backend and the scientific dependencies including python-flint and Zstandard. The directory includes licenses, notices, build environment inventory, registry, catalog, demo and the two manuals. The [dependency inventory](../results/e4/packaging/inventory.txt) lists installed build packages and may include tools unnecessary at runtime. The first-run example contains 96 hand-defined synthetic events generated from deterministic sequences for this project, with no ATLAS data or external assets. Distributed under the repository MIT license. Review transitive redistribution terms again before E5.

## Rebuild

Use the accepted 64-bit Windows native build, a matching .venv with requirements-studio.txt, and run from repository root. The bundled catalog and registry are committed. Regenerating them requires the cached original CERN indexes and the three historical policy manifests. The portable and installer hashes identify this specific build. Rebuilding can change metadata and hashes.

```powershell
.venv/Scripts/python.exe scripts/build_studio.py
.venv/Scripts/python.exe scripts/package_e4.py "C:/path/to/ISCC.exe"
```

The build uses Inno Setup 6.7.3 for the installer and separate Python zipfile creation with a CRC pass. Use a fresh checkout or move old build outputs before rebuilding. The signed Inno compiler installer was downloaded through WinGet with hash verification. No signing credentials or paid services were used. Use scripts/run_studio.ps1 for developer launch where permitted by local script policy.

The local setup cycle used a separate per-user installation directory and profile. [Installation evidence](../results/e4/packaging/setup-test.json) records process exits and checks for removal. Settings, cache, personal output and source data remain owned by the user. No Linux bundle was produced.
