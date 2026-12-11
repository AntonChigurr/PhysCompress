# M7.1 formal verification

PhysCompress formalizes real-valued four-momenta and certificates for the squared invariant mass of finite particle subsets. The exact Lean declarations, hypotheses, proof dependencies and per-theorem axiom results are in the [theorem registry](THEOREM_REGISTRY.md).

## Mathematical conventions

- A four-momentum has coordinates `(E, px, py, pz)` with metric signature `(+,-,-,-)`. Future-causal means `E ≥ 0` and `⟨p,p⟩ ≥ 0`. The scalar-product bound is nonnegative and permits equality, including collinear null vectors.
- The light-cone chart uses `q = E + pz`, `px = qx`, `py = qy` and `E − pz = q(x² + y²) + m²/q`. Positive `q` gives a future-causal momentum. The inverse covers the positive-`q` sector, and the boundary theorem covers the future massless ray `(E, 0, 0, −E)`, including zero. Setting `m = 0` gives the massless chart.
- The Gram expansion counts each diagonal once and each distinct pair in both orientations. By scalar-product symmetry the two orientations together give `2⟨pᵢ,pⱼ⟩`. The relative certificate is an absolute inequality with a relative right-hand side, so it applies directly when the original squared invariant mass is zero.
- For the mixed certificate, nonnegative allowances are assigned to the ordered cross terms. Their sum over the finite event is bounded by `B`. A budget assigned to a single unordered contribution `2⟨pᵢ,pⱼ⟩` can be split equally between its orientations. Every subset then has error at most `ε M² + B`, with the individual diagonal terms preserved exactly.

## Pinned environment

| Component | Version or revision |
| --- | --- |
| Verified environment | Ubuntu under WSL 2, x86-64 |
| Elan (WSL) | 4.4.0, `3cc76985a` |
| Lean | 4.36.0-rc2, `b35cb10cf2ced51a2fd1880cfdbf75c71ab7a35a` |
| Lake | 5.0.0-src+b35cb10 |
| Mathlib | `9d581dfff2e41de989072ea63abf3daf69311520` |
| Transitive dependencies | Eight Git revisions in [lake-manifest.json](../lake-manifest.json) |

Windows exposed Elan 4.2.4 and Lean/Lake shims, with no installed Elan toolchains. WSL supplied the matching toolchain and Mathlib cache. All nine cached dependency checkout revisions matched the manifest. The local build reused those checkouts through the ignored Lake directory. A fresh checkout obtains them through the pinned Lake configuration.

## Reproduce

From the project root in Ubuntu or WSL with Elan on the path, run the following. The cache command supplies prebuilt dependency artifacts.

```bash
lake exe cache get
set -o pipefail
lake build 2>&1 | tee docs/LAKE_BUILD.log
```

The root Lake target imports `PhysCompress.Audit`, which executes `#print axioms` for every theorem in the registry. The checked-in [complete Lake build log](LAKE_BUILD.log) records the build and audit output.

## Verification result

`lake build` exited successfully with 6,316 jobs and zero warnings. All 21 theorem declarations passed the kernel audit. Each depends on `propext`, `Classical.choice` and `Quot.sound`. The project proof sources contain zero `sorry` or `admit` tokens and declare no custom axioms. There are no outstanding proof obligations.
