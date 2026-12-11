module

public import PhysCompress.RobustCertificate
public import Mathlib.Analysis.Convex.SpecificFunctions.Basic

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

variable {E κ : Type*} [AddCommGroup E] [Module ℝ E]

/-- Preservation of real affine combinations with weights summing to one. -/
def PreservesBlend (f : E → ℝ) : Prop :=
  ∀ x y : E, ∀ a b : ℝ, a + b = 1 → f (a • x + b • y) = a * f x + b * f y

theorem blend_const (c : ℝ) : PreservesBlend (fun _ : E => c) := by
  intro x y a b hab
  calc
    c = (a + b) * c := by rw [hab, one_mul]
    _ = _ := by ring

theorem PreservesBlend.add {f g : E → ℝ} (hf : PreservesBlend f) (hg : PreservesBlend g) :
    PreservesBlend (fun t => f t + g t) := by
  intro x y a b hab
  change f _ + g _ = _
  rw [hf x y a b hab, hg x y a b hab]
  ring

theorem PreservesBlend.mul_const {f : E → ℝ} (hf : PreservesBlend f) (c : ℝ) :
    PreservesBlend (fun t => c * f t) := by
  intro x y a b hab
  change c * f _ = _
  rw [hf x y a b hab]
  ring

theorem PreservesBlend.exp_convex {f : E → ℝ} (hf : PreservesBlend f) :
    ConvexOn ℝ univ (fun t => Real.exp (f t)) := by
  refine ⟨convex_univ, ?_⟩
  intro x _ y _ a b ha hb hab
  change Real.exp (f (a • x + b • y)) ≤ _
  rw [hf x y a b hab]
  exact convexOn_exp.2 (mem_univ (f x)) (mem_univ (f y)) ha hb hab

omit [AddCommGroup E] [Module ℝ E] in
theorem exp_sum_pos (s : Finset κ) (c : κ → ℝ) (A : κ → E → ℝ)
    (hc : ∀ k ∈ s, 0 ≤ c k) (hp : ∃ k ∈ s, 0 < c k) (x : E) :
    0 < ∑ k ∈ s, c k * Real.exp (A k x) := by
  obtain ⟨k, hk, hpk⟩ := hp
  exact Finset.sum_pos' (fun i hi => mul_nonneg (hc i hi) (Real.exp_pos _).le)
    ⟨k, hk, mul_pos hpk (Real.exp_pos _)⟩

theorem finite_log_sum_exp_convex (s : Finset κ) (c : κ → ℝ) (A : κ → E → ℝ)
    (hc : ∀ k ∈ s, 0 ≤ c k) (hp : ∃ k ∈ s, 0 < c k)
    (hA : ∀ k ∈ s, PreservesBlend (A k)) :
    ConvexOn ℝ univ (fun x => Real.log (∑ k ∈ s, c k * Real.exp (A k x))) := by
  let S := fun x => ∑ k ∈ s, c k * Real.exp (A k x)
  have hS (x : E) : 0 < S x := exp_sum_pos s c A hc hp x
  have normalize (x : E) (z : ℝ) :
      (∑ k ∈ s, c k * Real.exp (A k x - z)) = S x / Real.exp z := by
    simp only [Real.exp_sub, ← mul_div_assoc, Finset.sum_div, S]
  refine ⟨convex_univ, ?_⟩
  intro x _ y _ a b ha hb hab
  let z := a * Real.log (S x) + b * Real.log (S y)
  have hterm (k : κ) (hk : k ∈ s) :
      Real.exp (A k (a • x + b • y) - z) ≤
        a * Real.exp (A k x - Real.log (S x)) + b * Real.exp (A k y - Real.log (S y)) := by
    rw [hA k hk x y a b hab]
    have hm := convexOn_exp.2
      (mem_univ (A k x - Real.log (S x))) (mem_univ (A k y - Real.log (S y))) ha hb hab
    convert hm using 2
    simp only [smul_eq_mul, z]
    ring
  have h := Finset.sum_le_sum fun k hk => mul_le_mul_of_nonneg_left (hterm k hk) (hc k hk)
  simp only [mul_add, mul_left_comm (c _), Finset.sum_add_distrib, ← Finset.mul_sum] at h
  rw [normalize, normalize, normalize, Real.exp_log (hS x), Real.exp_log (hS y),
    div_self (hS x).ne', div_self (hS y).ne', mul_one, mul_one, hab] at h
  change Real.log (S (a • x + b • y)) ≤ z
  apply Real.exp_le_exp.mp
  rw [Real.exp_log (hS _)]
  simpa using (div_le_iff₀ (Real.exp_pos z)).mp h

end
end PhysCompress
