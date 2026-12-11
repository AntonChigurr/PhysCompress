module

public import PhysCompress.Geometry

@[expose] public section

open scoped BigOperators

namespace PhysCompress

noncomputable section

variable {ι κ : Type*}

def totalMomentum (s : Finset ι) (p : ι → FourMomentum) : FourMomentum :=
  ⟨∑ i ∈ s, (p i).e, ∑ i ∈ s, (p i).px, ∑ i ∈ s, (p i).py, ∑ i ∈ s, (p i).pz⟩

def invariantMassSq (s : Finset ι) (p : ι → FourMomentum) : ℝ :=
  minkowski (totalMomentum s p) (totalMomentum s p)

def gram (p : ι → FourMomentum) (ij : ι × ι) : ℝ :=
  minkowski (p ij.1) (p ij.2)

/-- Both orientations of each distinct pair occur, each with coefficient one. -/
def crossPairs [DecidableEq ι] (s : Finset ι) : Finset (ι × ι) :=
  (s ×ˢ s).filter (fun ij => ij.1 ≠ ij.2)

theorem invariantMassSq_gram (s : Finset ι) (p : ι → FourMomentum) :
    invariantMassSq s p = ∑ ij ∈ s ×ˢ s, gram p ij := by
  rw [Finset.sum_product]
  simp only [invariantMassSq, totalMomentum, gram, minkowski, Finset.sum_sub_distrib,
    Finset.mul_sum, mul_comm]

theorem gram_nonneg (u : Finset ι) (p : ι → FourMomentum)
    (hp : ∀ i ∈ u, FutureCausal (p i)) (ij : ι × ι) (hij : ij ∈ u ×ˢ u) :
    0 ≤ gram p ij := by
  obtain ⟨hi, hj⟩ := Finset.mem_product.mp hij
  exact minkowski_nonneg _ _ (hp _ hi) (hp _ hj)

theorem invariantMassSq_expansion [DecidableEq ι] (s : Finset ι) (p : ι → FourMomentum) :
    invariantMassSq s p =
      (∑ i ∈ s, minkowski (p i) (p i)) + ∑ ij ∈ crossPairs s, gram p ij := by
  rw [invariantMassSq_gram]
  have hdiag : (∑ ij ∈ (s ×ˢ s).filter (fun ij => ij.1 = ij.2), gram p ij) =
      ∑ i ∈ s, minkowski (p i) (p i) := by
    rw [Finset.sum_filter, Finset.sum_product]
    apply Finset.sum_congr rfl
    intro i hi
    rw [Finset.sum_eq_single i]
    · simp [gram]
    · intro j _ hji
      simp [Ne.symm hji]
    · exact fun hn => (hn hi).elim
  rw [← hdiag]
  exact (Finset.sum_filter_add_sum_filter_not _ (fun ij : ι × ι => ij.1 = ij.2) _).symm

theorem invariantMassSq_pair [DecidableEq ι] (p : ι → FourMomentum)
    (i j : ι) (hij : i ≠ j) :
    invariantMassSq {i, j} p =
      minkowski (p i) (p i) + minkowski (p j) (p j) + 2 * minkowski (p i) (p j) := by
  rw [invariantMassSq_gram, Finset.sum_product]
  simp [Finset.sum_insert, hij, gram, minkowski]
  ring

theorem finite_sum_mixed (t : Finset κ) (g g' a : κ → ℝ) (ε : ℝ)
    (h : ∀ k ∈ t, |g' k - g k| ≤ ε * g k + a k) :
    |(∑ k ∈ t, g' k) - ∑ k ∈ t, g k| ≤ ε * (∑ k ∈ t, g k) + ∑ k ∈ t, a k := by
  rw [← Finset.sum_sub_distrib, Finset.mul_sum, ← Finset.sum_add_distrib]
  exact (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum h)

/-- Entrywise relative bounds sum over every subset, with no division by its mass. -/
theorem relative_error_all_subsets (u : Finset ι) (p p' : ι → FourMomentum) (ε : ℝ)
    (h : ∀ i ∈ u, ∀ j ∈ u,
      |minkowski (p' i) (p' j) - minkowski (p i) (p j)| ≤ ε * minkowski (p i) (p j)) :
    ∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p := by
  intro s hs
  simp only [invariantMassSq_gram]
  simpa using finite_sum_mixed (s ×ˢ s) (gram p) (gram p') (fun _ => 0) ε
    (fun ij hij => by
      obtain ⟨hi, hj⟩ := Finset.mem_product.mp hij
      simpa [gram] using h ij.1 (hs hi) ij.2 (hs hj))

theorem massless_pair_constraints_necessary [DecidableEq ι] (u : Finset ι)
    (p p' : ι → FourMomentum) (ε : ℝ)
    (hp : ∀ i ∈ u, minkowski (p i) (p i) = 0)
    (hp' : ∀ i ∈ u, minkowski (p' i) (p' i) = 0)
    (h : ∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p) :
    ∀ i ∈ u, ∀ j ∈ u, i ≠ j →
      |minkowski (p' i) (p' j) - minkowski (p i) (p j)| ≤ ε * minkowski (p i) (p j) := by
  intro i hi j hj hij
  have hpair := h {i, j} (by
    intro k hk
    rcases Finset.mem_insert.mp hk with rfl | hk
    · exact hi
    · rwa [Finset.mem_singleton.mp hk])
  rw [invariantMassSq_pair p' i j hij, invariantMassSq_pair p i j hij] at hpair
  simp only [hp i hi, hp j hj, hp' i hi, hp' j hj, add_zero, zero_add] at hpair
  rw [← mul_sub, abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 2)] at hpair
  linarith

theorem massless_pair_constraints_iff [DecidableEq ι] (u : Finset ι)
    (p p' : ι → FourMomentum) (ε : ℝ)
    (hp : ∀ i ∈ u, minkowski (p i) (p i) = 0)
    (hp' : ∀ i ∈ u, minkowski (p' i) (p' i) = 0) :
    (∀ i ∈ u, ∀ j ∈ u, i ≠ j →
      |minkowski (p' i) (p' j) - minkowski (p i) (p j)| ≤ ε * minkowski (p i) (p j)) ↔
    (∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p) := by
  refine ⟨?_, massless_pair_constraints_necessary u p p' ε hp hp'⟩
  intro h
  apply relative_error_all_subsets u p p' ε
  intro i hi j hj
  by_cases hij : i = j
  · subst j
    simp [hp i hi, hp' i hi]
  · exact h i hi j hj hij

theorem mixed_error_certificate [DecidableEq ι] (u : Finset ι)
    (p p' : ι → FourMomentum) (ε B : ℝ) (a : ι × ι → ℝ)
    (hε : 0 ≤ ε)
    (hp : ∀ i ∈ u, FutureCausal (p i))
    (hshell : ∀ i ∈ u, minkowski (p' i) (p' i) = minkowski (p i) (p i))
    (ha : ∀ ij ∈ crossPairs u, 0 ≤ a ij)
    (hbudget : (∑ ij ∈ crossPairs u, a ij) ≤ B)
    (hcross : ∀ ij ∈ crossPairs u, |gram p' ij - gram p ij| ≤ ε * gram p ij + a ij) :
    ∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p + B := by
  intro s hs
  have hsubset : crossPairs s ⊆ crossPairs u := by
    intro ij hij
    obtain ⟨hm, hne⟩ := Finset.mem_filter.mp hij
    obtain ⟨hi, hj⟩ := Finset.mem_product.mp hm
    exact Finset.mem_filter.mpr ⟨Finset.mem_product.mpr ⟨hs hi, hs hj⟩, hne⟩
  have hdiag : (∑ i ∈ s, minkowski (p' i) (p' i)) = ∑ i ∈ s, minkowski (p i) (p i) :=
    Finset.sum_congr rfl (fun i hi => hshell i (hs hi))
  have hdiag0 : 0 ≤ ∑ i ∈ s, minkowski (p i) (p i) :=
    Finset.sum_nonneg (fun i hi => (hp i (hs hi)).2)
  have hlocal := finite_sum_mixed (crossPairs s) (gram p) (gram p') a ε
    (fun ij hij => hcross ij (hsubset hij))
  have habs := (Finset.sum_le_sum_of_subset_of_nonneg hsubset
    (fun ij hij _ => ha ij hij)).trans hbudget
  rw [invariantMassSq_expansion s p', invariantMassSq_expansion s p, hdiag, add_sub_add_left_eq_sub]
  rw [mul_add]
  linarith [mul_nonneg hε hdiag0]

theorem massive_cross_constraints_sufficient [DecidableEq ι] (u : Finset ι)
    (p p' : ι → FourMomentum) (ε : ℝ) (hε : 0 ≤ ε)
    (hp : ∀ i ∈ u, FutureCausal (p i))
    (hshell : ∀ i ∈ u, minkowski (p' i) (p' i) = minkowski (p i) (p i))
    (hcross : ∀ ij ∈ crossPairs u, |gram p' ij - gram p ij| ≤ ε * gram p ij) :
    ∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p := by
  simpa using mixed_error_certificate u p p' ε 0 (fun _ => 0) hε hp hshell
    (fun _ _ => le_rfl) (by simp) (fun ij hij => by simpa using hcross ij hij)

end

end PhysCompress
