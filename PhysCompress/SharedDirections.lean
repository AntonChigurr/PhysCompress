module

public import PhysCompress.CorrelatedCertificate

@[expose] public section

namespace PhysCompress.TreeEvent

noncomputable section

variable {V I : Type*} [Fintype V] [DecidableEq V] (P : TreeEvent V I)

/-- Every pair of coincident original directions is assigned the same vertex. -/
def CanonicalDirections : Prop :=
  ∀ i j, P.x (P.vertex i) = P.x (P.vertex j) →
    P.y (P.vertex i) = P.y (P.vertex j) → P.vertex i = P.vertex j

omit [Fintype V] [DecidableEq V] in
theorem shared_vertex (h : P.CanonicalDirections) (e : TreeErrors V I) (i j : I)
    (hx : P.x (P.vertex i) = P.x (P.vertex j)) (hy : P.y (P.vertex i) = P.y (P.vertex j))
    [DecidableEq V] :
    P.correctedX e (P.vertex i) = P.correctedX e (P.vertex j) ∧
      P.correctedY e (P.vertex i) = P.correctedY e (P.vertex j) := by
  rw [h i j hx hy]
  exact ⟨rfl, rfl⟩

omit [Fintype V] in
theorem shared_pair_zero (e : TreeErrors V I) (i j : I) (h : P.vertex i = P.vertex j) :
    P.pair e i j = 0 := by
  rw [pair, reconstructed, reconstructed, massless_pair_identity, h]
  ring

omit [Fintype V] in
theorem shared_energy_independent (e f : TreeErrors V I) (i : I)
    (hx : e.x = f.x) (hy : e.y = f.y) (hrx : e.rootX = f.rootX) (hry : e.rootY = f.rootY)
    (hh : e.energy i = f.energy i) :
    P.reconstructed e i = P.reconstructed f i := by
  simp [reconstructed, correctedX, correctedY, hx, hy, hrx, hry, hh]

theorem shared_criterion (r : TreeRadii V I) (ε : ℝ) (i j : I)
    (h : P.vertex i = P.vertex j) : P.criterion r ε i j := by
  simp [criterion, NullCriterion, angularUpper, referenceAngular, angularSq, unchanged,
    proxy, endpoint, RootedTree.pathRadius, RootedTree.pathSign, h]

theorem distinct_directions_suffice [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    (ε : ℝ) (U : Finset I) (hq : ∀ i ∈ U, 0 < P.q i)
    (h : ∀ i ∈ U, ∀ j ∈ U, P.vertex i ≠ P.vertex j → P.criterion r ε i j) :
    ∀ e, r.Admits e → ∀ s ⊆ U,
      |invariantMassSq s (P.reconstructed e) - invariantMassSq s P.original| ≤
        ε * invariantMassSq s P.original := by
  apply (P.event_robust_iff r hr ε U hq).mpr
  intro i hi j hj _
  by_cases he : P.vertex i = P.vertex j
  · exact P.shared_criterion r ε i j he
  · exact h i hi j hj he

end
end PhysCompress.TreeEvent
