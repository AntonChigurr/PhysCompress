# E3.2-B proposal | mixed signed events

Design only. The [pilot evidence](ATLAS_FALLBACK_RESEARCH.md) remains frozen at 1,000 entries, 6,709 objects, 608 eligible events and 392 whole-event escapes. There are 459 negative jet words and 80 muons without stored total energy or mass. Counts of affected events overlap. No reclassification enters E3.2-A.

## Bind semantics to provenance

Require the original file hash, tree, collection/branch schema, units, file writer ROOT 6.28/10, metadata production release Athena 24.0.21 and a versioned policy identifier. Independently check producer and calibration provenance before use. A file writer version alone does not prove an upstream convention.

- [Muon_v1 at 24.0.21](https://gitlab.cern.ch/atlas/athena/-/blob/release/24.0.21/Event/xAOD/xAODMuon/Root/Muon_v1.cxx) uses 105.6583715 MeV. Retain the three source float words. Tag the mass as derived and bind its compiled binary64 constant. Test against xAOD m(), p4() and genvecP4(). Enclose the full evaluation of E² = (pt cosh η)² + m², with consistent conversion of MeV and GeV. Reject an unknown convention or an ambiguous enclosure.
- [Jet_v1](https://gitlab.cern.ch/atlas/athena/-/blob/release/24.0.21/Event/xAOD/xAODJet/Root/Jet_v1.cxx) and [JetTypes](https://gitlab.cern.ch/atlas/athena/-/blob/release/24.0.21/Event/xAOD/xAODJet/xAODJet/JetTypes.h) delegate to [ROOT PtEtaPhiM4D](https://github.com/root-project/root/blob/v6-28-10/math/genvector/inc/Math/GenVector/PtEtaPhiM4D.h). For negative m, μ = −m² subject to ROOT's negative mass guard. Preserve every signed source word, including zero signs. Compare the reference constructor and energy accessor bitwise. Treat an activated or uncertain guard as requiring full fallback. Never alter the native word to force a causal interpretation.

## Mathematical obligations

Use signature (+,−,−,−), μᵢ = pᵢ·pᵢ and Cᵢⱼ = 2 pᵢ·pⱼ. Bilinearity expands the square of the subset sum. Symmetry combines the ordered off-diagonal terms into unordered pairs, with no sign hypothesis.

    M²(S) = Σᵢ∈S μᵢ + Σᵢ<ⱼ∈S Cᵢⱼ
    ΔM²(S) = Σᵢ∈S Δμᵢ + Σᵢ<ⱼ∈S ΔCᵢⱼ
    |ΔM²(S)| ≤ Σᵢ∈S |Δμᵢ| + Σᵢ<ⱼ∈S |ΔCᵢⱼ| ≤ B(S)

The first inequality applies the finite triangle inequality twice. Choose nonnegative certified budgets dᵢ and bᵢⱼ for each absolute error and sum the applicable budgets to get B(S). A global budget also bounds every subset. Exact native preservation gives zero diagonal error only when the semantics and reconstruction are identical.

For requested S obtain a certified interval [L,U] for the original signed square. Set D = max(0,L,−U). If D > 0 and B(S) ≤ εD then |ΔM²(S)| ≤ ε|M²(S)|. If the interval straddles zero, refine it, prove exact equality or give only the absolute guarantee. At true zero require zero error for a relative claim. For example, contributions 1 and −1+δ can sum to δ while a perturbation of ε to the first term alone meets its individual relative bound. The aggregate relative error ε/δ is unbounded. A finite list of requested subsets does not certify every other subset. Universal claims need a uniform lower bound or complete enumeration, including singletons.

## Candidate wire design and validation gates

Propose a separately versioned container with policy digest, signed convention IDs, per-event collection sizes and ordinal bitmap followed by supported payload and escaped rows in increasing ordinal order. Bind each escape to entry, collection, index, reason, byte width and checked offset. Keep MET and all native signed mass words in a lossless lane. Demand exact length, unique ownership, monotone offsets, zero padding, total coverage, checksum and source hash before reconstruction. Reject unknown policy IDs. Leave AT1 and PCS1 unchanged.

| Pair | Required check |
|---|---|
| Supported / supported | Current exact canonical check plus source-to-export enclosure including diagonal conversion |
| Supported / escaped | Evaluate both signed products with the unchanged escaped four-vector and the moving supported endpoint. Certify the difference against an absolute budget |
| Escaped / escaped | Compare both original rows exactly. Claim zero physical error only for identical defined semantics |

The independent decoder must rebuild the original ordering and recompute every requested bound. Undefined energy, invalid ordinals, inconclusive comparison or an unmet full-event guarantee requires whole-event lossless fallback with an explicit uncertified status. Even a whole-event copy cannot define unknown physics. Test sign changes, cancellation, near-zero pairs, mixed ordering, duplicate ordinals, malformed offsets and version mismatches. Require new Lean proofs for signed expansion, triangle bounds and lower-bound conversion, plus producer fixtures and independent source checks, before proposing deployment.
