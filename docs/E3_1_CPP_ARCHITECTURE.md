# E3.1 | Native computational boundary

The accepted release is 6707c9681a861bc3d0da1e0f1e2ba116fb2c7f95 (v0.1.0-alpha). The checkout was clean and the remote tag matched before development. [Baseline hashes](../results/e3_1/manifests/reference.json) use SHA-256 of LF-normalized source bytes. Golden vectors preceded the writer.

The C++20 static library physcore exposes Particle and a command interface in [core.hpp](../cpp/include/physcompress/core.hpp). It links the static Zstandard library. The CLI is a thin JSON process adapter. Neither embeds Python. Implementation units included by core.cpp share a private compilation context to limit Boost and JSON template compilation. arithmetic.inc handles word semantics and exact checks. wire.inc handles bounded byte streams and compression. px.inc restores PX5. encoder.inc generates candidates. legacy.inc handles v4, AT1 and PCS1. driver.inc owns file operations and command dispatch. tests.inc runs bounded test commands. Scientific code has no Qt dependency.

## Dependencies

Boost.Multiprecision cpp_int avoids fixed-size overflow and supplies the measured integer comparison kernel. cpp_rational normalizes input tolerances and final maxima and provides a separate Cartesian reference. Both use header-only Boost Software License code and compile with MSVC and GCC. Direct general rational operations normalize frequently. Dyadic scaling avoids those reductions inside the pair loop. The Windows build used headers from the WSL Boost 1.90.0 installation. Windows CI pins the upstream 1.90.0 archive. Ubuntu CI uses the 1.83 development series. No speed ranking against unmeasured libraries is claimed.

GMP offers another integer backend and MPFR supports directed rounding, but each adds separate binary builds, deployment and license requirements. Existing python-flint Arb remains responsible for source transcendental enclosures. No native interval shortcut is enabled. [Dependency setup](../cpp/deps.py) pins nlohmann JSON 3.11.3 and the exact Zstandard 1.6.0 amalgamation from python-zstandard 0.26.0 by SHA-256. Both writers use level 3, content size, frame checksum and no dictionary.

The Studio worker invokes one child at a time per job. Task-level concurrency remains capped at four. Process boundaries support future batched implementations. No internal parallelism, GPU, learned model or independent validation sample was introduced.
