module

public import PhysCompress.Existence

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

theorem finite_log_sum_exp_strict {E κ : Type*} [AddCommGroup E] [Module ℝ E]
    (s : Finset κ) (c : κ → ℝ) (A : κ → E → ℝ)
    (hc : ∀ k ∈ s, 0 ≤ c k) (hA : ∀ k ∈ s, PreservesBlend (A k))
    (x y : E) (a b : ℝ) (ha : 0 < a) (hb : 0 < b) (hab : a + b = 1)
    (hsep : ∃ k ∈ s, ∃ l ∈ s, 0 < c k ∧ 0 < c l ∧ A k x - A k y ≠ A l x - A l y) :
    Real.log (∑ k ∈ s, c k * Real.exp (A k (a • x + b • y))) <
      a * Real.log (∑ k ∈ s, c k * Real.exp (A k x)) +
        b * Real.log (∑ k ∈ s, c k * Real.exp (A k y)) := by
  obtain ⟨k, hk, l, hl, hck, hcl, hkl⟩ := hsep
  let S := fun z => ∑ i ∈ s, c i * Real.exp (A i z)
  have hS (z : E) : 0 < S z := exp_sum_pos s c A hc ⟨k, hk, hck⟩ z
  have norm (z : E) (r : ℝ) :
      (∑ i ∈ s, c i * Real.exp (A i z - r)) = S z / Real.exp r := by
    simp only [Real.exp_sub, ← mul_div_assoc, Finset.sum_div, S]
  let r := a * Real.log (S x) + b * Real.log (S y)
  have blend (i : κ) (hi : i ∈ s) :
      A i (a • x + b • y) - r =
        a * (A i x - Real.log (S x)) + b * (A i y - Real.log (S y)) := by
    rw [hA i hi x y a b hab]
    dsimp [r]
    ring
  have weak (i : κ) (hi : i ∈ s) :
      c i * Real.exp (A i (a • x + b • y) - r) ≤
        c i * (a * Real.exp (A i x - Real.log (S x)) + b * Real.exp (A i y - Real.log (S y))) := by
    rw [blend i hi]
    exact mul_le_mul_of_nonneg_left (convexOn_exp.2 (mem_univ _) (mem_univ _) ha.le hb.le hab) (hc i hi)
  have choose : ∃ i ∈ s, 0 < c i ∧ A i x - Real.log (S x) ≠ A i y - Real.log (S y) := by
    by_cases he : A k x - Real.log (S x) = A k y - Real.log (S y)
    · refine ⟨l, hl, hcl, fun he' => hkl ?_⟩
      linarith only [he, he']
    · exact ⟨k, hk, hck, he⟩
  obtain ⟨i, hi, hci, hd⟩ := choose
  have ht := Finset.sum_lt_sum weak (show ∃ j ∈ s, _ from ⟨i, hi, by
    rw [blend i hi]
    exact mul_lt_mul_of_pos_left (strictConvexOn_exp.2 (mem_univ _) (mem_univ _) hd ha hb hab) hci⟩)
  simp only [mul_add, mul_left_comm (c _), Finset.sum_add_distrib, ← Finset.mul_sum] at ht
  rw [norm, norm, norm, Real.exp_log (hS x), Real.exp_log (hS y),
    div_self (hS x).ne', div_self (hS y).ne', mul_one, mul_one, hab] at ht
  change Real.log (S (a • x + b • y)) < r
  apply Real.exp_lt_exp.mp
  rw [Real.exp_log (hS _)]
  simpa using (div_lt_iff₀ (Real.exp_pos r)).mp ht

theorem finite_log_sum_exp_strict_convex {E κ : Type*} [AddCommGroup E] [Module ℝ E]
    (s : Finset κ) (c : κ → ℝ) (A : κ → E → ℝ)
    (hc : ∀ k ∈ s, 0 ≤ c k) (hA : ∀ k ∈ s, PreservesBlend (A k))
    (hsep : ∀ x y : E, x ≠ y →
      ∃ k ∈ s, ∃ l ∈ s, 0 < c k ∧ 0 < c l ∧ A k x - A k y ≠ A l x - A l y) :
    StrictConvexOn ℝ univ (fun x => Real.log (∑ k ∈ s, c k * Real.exp (A k x))) := by
  refine ⟨convex_univ,?_⟩
  intro x _ y _ hxy a b ha hb hab
  exact finite_log_sum_exp_strict s c A hc hA x y a b ha hb hab (hsep x y hxy)

variable {ι : Type*}

def PairAgrees (x y : LogAllocation ι) (i j : ι) : Prop :=
  ∀ k : Fin 3, x (i,k) = y (i,k) ∧ x (j,k) = y (j,k)

theorem pairF_local_congr (p : ι → NominalParticle) (ε : ℝ) (i j : ι)
    (x y : LogAllocation ι) (h : PairAgrees x y i j) :
    pairF p ε i j x = pairF p ε i j y := by
  simp only [pairF, pairQ, (h 0).1, (h 0).2, (h 1).1, (h 1).2, (h 2).1, (h 2).2]

theorem pairQ_log_directional_strict (p : ι → NominalParticle) (i j : ι)
    (hD : 0 < separation p i j) (x y : LogAllocation ι) (a b : ℝ)
    (ha : 0 < a) (hb : 0 < b) (hab : a + b = 1)
    (hd : x (i,1) ≠ y (i,1) ∨ x (j,1) ≠ y (j,1) ∨ x (i,2) ≠ y (i,2) ∨ x (j,2) ≠ y (j,2)) :
    Real.log (pairQ p i j (a • x + b • y)) <
      a * Real.log (pairQ p i j x) + b * Real.log (pairQ p i j y) := by
  let dx := |(p i).x - (p j).x|
  let dy := |(p i).y - (p j).y|
  let A := fun (k : AngularTerm) (z : LogAllocation ι) =>
    angularRate (z (i,1)) (z (j,1)) (z (i,2)) (z (j,2)) k
  have axes : 0 < dx ∨ 0 < dy := by
    by_contra! h
    have hx : dx = 0 := le_antisymm h.1 (abs_nonneg _)
    have hy : dy = 0 := le_antisymm h.2 (abs_nonneg _)
    change 0 < dx ^ 2 + dy ^ 2 at hD
    simp [hx,hy] at hD
  obtain ⟨k, hc, hzero⟩ : ∃ k : AngularTerm, 0 < angularWeight dx dy k ∧ ∀ z, A k z = 0 := by
    rcases axes with hx | hy
    · exact ⟨(false,0,0), by simpa [angularWeight, axisWeight] using mul_pos hx hx,
        fun _ => by simp [A,angularRate,axisRate]⟩
    · exact ⟨(true,0,0), by simpa [angularWeight, axisWeight] using mul_pos hy hy,
        fun _ => by simp [A,angularRate,axisRate]⟩
  have hd' : ∃ l : AngularTerm, 0 < angularWeight dx dy l ∧ A l x ≠ A l y := by
    rcases hd with h | h | h | h
    · refine ⟨(false,1,1), by norm_num [angularWeight,axisWeight], ?_⟩
      intro e
      apply h
      have he : x (i,1) + x (i,1) = y (i,1) + y (i,1) := by
        simpa [A,angularRate,axisRate] using e
      linarith only [he]
    · refine ⟨(false,2,2), by norm_num [angularWeight,axisWeight], ?_⟩
      intro e
      apply h
      have he : x (j,1) + x (j,1) = y (j,1) + y (j,1) := by
        simpa [A,angularRate,axisRate] using e
      linarith only [he]
    · refine ⟨(true,1,1), by norm_num [angularWeight,axisWeight], ?_⟩
      intro e
      apply h
      have he : x (i,2) + x (i,2) = y (i,2) + y (i,2) := by
        simpa [A,angularRate,axisRate] using e
      linarith only [he]
    · refine ⟨(true,2,2), by norm_num [angularWeight,axisWeight], ?_⟩
      intro e
      apply h
      have he : x (j,2) + x (j,2) = y (j,2) + y (j,2) := by
        simpa [A,angularRate,axisRate] using e
      linarith only [he]
  obtain ⟨l, hl, hld⟩ := hd'
  have h := finite_log_sum_exp_strict Finset.univ (angularWeight dx dy) A
    (fun k _ => angular_weight_nonneg dx dy (abs_nonneg _) (abs_nonneg _) k)
    (fun k _ => angular_rate_affine _ _ _ _ (blend_coordinate _) (blend_coordinate _)
      (blend_coordinate _) (blend_coordinate _) k) x y a b ha hb hab
    ⟨k, Finset.mem_univ _, l, Finset.mem_univ _, hc, hl, by
      rw [hzero, hzero, sub_self]
      exact Ne.symm (sub_ne_zero.mpr hld)⟩
  simpa only [A, angular_exp_sum, pairQ, dx, dy] using h

theorem pairF_directional_strict (p : ι → NominalParticle) (ε : ℝ) (i j : ι)
    (hD : 0 < separation p i j) (x y : LogAllocation ι) (a b : ℝ)
    (ha : 0 < a) (hb : 0 < b) (hab : a + b = 1) (hd : ¬ PairAgrees x y i j) :
    pairF p ε i j (a • x + b • y) < a * pairF p ε i j x + b * pairF p ε i j y := by
  have ei := (blend_coordinate (i,0)).exp_convex.2 (mem_univ x) (mem_univ y) ha.le hb.le hab
  have ej := (blend_coordinate (j,0)).exp_convex.2 (mem_univ x) (mem_univ y) ha.le hb.le hab
  have q := (pairQ_log_convex p i j).2 (mem_univ x) (mem_univ y) ha.le hb.le hab
  have const := congrArg (fun t => t * Real.log ((1 + ε) * separation p i j)) hab
  by_cases hi : x (i,0) = y (i,0)
  · by_cases hj : x (j,0) = y (j,0)
    · have h : x (i,1) ≠ y (i,1) ∨ x (j,1) ≠ y (j,1) ∨
          x (i,2) ≠ y (i,2) ∨ x (j,2) ≠ y (j,2) := by
        by_contra! hh
        apply hd
        intro k
        fin_cases k
        · exact ⟨hi,hj⟩
        · exact ⟨hh.1,hh.2.1⟩
        · exact ⟨hh.2.2.1,hh.2.2.2⟩
      have qs := pairQ_log_directional_strict p i j hD x y a b ha hb hab h
      simp only [smul_eq_mul] at ei ej ⊢
      unfold pairF
      linarith only [ei, ej, qs, const]
    · have es := strictConvexOn_exp.2 (mem_univ _) (mem_univ _) hj ha hb hab
      change Real.exp ((a • x + b • y) (j,0)) < a * Real.exp (x (j,0)) + b * Real.exp (y (j,0)) at es
      simp only [smul_eq_mul] at ei q ⊢
      unfold pairF
      linarith only [ei, es, q, const]
  · have es := strictConvexOn_exp.2 (mem_univ _) (mem_univ _) hi ha hb hab
    change Real.exp ((a • x + b • y) (i,0)) < a * Real.exp (x (i,0)) + b * Real.exp (y (i,0)) at es
    simp only [smul_eq_mul] at ej q ⊢
    unfold pairF
    linarith only [es, ej, q, const]

end
end PhysCompress
