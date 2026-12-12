module

public import PhysCompress.MassiveTreeExtrema

@[expose] public section

namespace PhysCompress.MassiveTree

noncomputable section

variable {V I : Type*} (P : MassiveTree V I)

theorem unordered_expansion [LinearOrder I] (s : Finset I) :
    invariantMassSq s P.source = (∑ i ∈ s, P.μ i) +
      ∑ ij ∈ (s ×ˢ s).filter (fun a => a.1 < a.2), P.cross ij.1 ij.2 := by
  rw [invariantMassSq_expansion]
  congr 1
  · exact Finset.sum_congr rfl fun i _ => (P.source_shell i).2
  let t := (s ×ˢ s).filter (fun a => a.1 < a.2)
  let u := (s ×ˢ s).filter (fun a => a.2 < a.1)
  have split : crossPairs s = t ∪ u := by
    ext a
    simp [crossPairs, t, u, ← and_or_left]
  have hd : Disjoint t u := by
    apply Finset.disjoint_left.mpr
    intro a ha hb
    exact (Finset.mem_filter.mp ha).2.not_gt (Finset.mem_filter.mp hb).2
  have eq : ∑ a ∈ u, gram P.source a = ∑ a ∈ t, gram P.source a := by
    apply Finset.sum_bij' (fun a _ => a.swap) (fun a _ => a.swap)
    case h =>
      intro a _
      simp only [gram, Prod.fst_swap, Prod.snd_swap, minkowski]
      ring
    all_goals simp [u,t,and_comm]
  rw [split, Finset.sum_union hd, eq, ← two_mul, Finset.mul_sum]
  rfl

variable [DecidableEq V] [Fintype V] [DecidableEq I]

theorem subset_bound (r : TreeRadii V I) (hr : r.Nonneg) {ε : ℝ} (hε : 0 ≤ ε)
    (u : Finset I) (hc : ∀ i ∈ u, ∀ j ∈ u, i ≠ j → P.criterion r ε i j)
    (e : TreeErrors V I) (he : r.Admits e) (s : Finset I) (hs : s ⊆ u) :
    |invariantMassSq s (P.restored e) - invariantMassSq s P.source| ≤
      ε * (invariantMassSq s P.source - ∑ i ∈ s, P.μ i) ∧
    ε * (invariantMassSq s P.source - ∑ i ∈ s, P.μ i) ≤ ε * invariantMassSq s P.source := by
  constructor
  · have h := finite_sum_mixed (crossPairs s) (gram P.source) (gram (P.restored e))
        (fun _ => 0) ε (by
          intro a ha
          obtain ⟨hm,hn⟩ := Finset.mem_filter.mp ha
          obtain ⟨hi,hj⟩ := Finset.mem_product.mp hm
          have b := (P.robust_iff r hr hε _ _ hn).mpr (hc _ (hs hi) _ (hs hj) hn) e he
          rw [changed, cross, ← mul_sub, abs_mul, abs_of_pos (by norm_num : (0:ℝ)<2)] at b
          unfold gram
          linarith only [b])
    have d : (∑ i ∈ s, minkowski (P.source i) (P.source i)) = ∑ i ∈ s, P.μ i :=
      Finset.sum_congr rfl fun i _ => (P.source_shell i).2
    have d' : (∑ i ∈ s, minkowski (P.restored e i) (P.restored e i)) = ∑ i ∈ s, P.μ i :=
      Finset.sum_congr rfl fun i _ => (P.restored_shell e i).2
    rw [invariantMassSq_expansion, invariantMassSq_expansion, d, d',
      add_sub_add_left_eq_sub, add_sub_cancel_left]
    simpa using h
  · exact mul_le_mul_of_nonneg_left (sub_le_self _ (Finset.sum_nonneg fun i _ => P.hμ i)) hε

theorem massless_recovery (hz : ∀ i, P.μ i = 0) (r : TreeRadii V I) (hr : r.Nonneg)
    (ε : ℝ) (u : Finset I) :
    (∀ e, r.Admits e → ∀ s ⊆ u,
      |invariantMassSq s (P.restored e) - invariantMassSq s P.source| ≤
      ε * invariantMassSq s P.source) ↔
    ∀ i ∈ u, ∀ j ∈ u, i ≠ j → P.toTreeEvent.criterion r ε i j := by
  have a : P.source = P.original := by funext i; simp [source, hz, mu_null, TreeEvent.original]
  have b (e : TreeErrors V I) : P.restored e = P.reconstructed e := by
    funext i
    simp [restored, hz, mu_null, TreeEvent.reconstructed]
  simp only [a,b]
  exact P.event_robust_iff r hr ε u (fun i _ => P.hq i)

end
end PhysCompress.MassiveTree
