module

public import PhysCompress.MassiveExtrema
public import PhysCompress.Gradients

@[expose] public section

namespace PhysCompress

noncomputable section

theorem log_left_sensitivity (K B C D : ℝ) :
    HasDerivAt (fun u => massiveEnergy K B C D u 0) (K*D-B+C) 0 := by
  have h := (((Real.hasDerivAt_exp (0 : ℝ)).const_mul K).mul_const D).add
    (((hasDerivAt_id' (0 : ℝ)).neg.exp).const_mul B)
  have t := h.add ((Real.hasDerivAt_exp (0 : ℝ)).const_mul C)
  simp only [massiveEnergy, add_zero, zero_sub, sub_zero]
  convert t using 1
  simp
  ring

theorem log_right_sensitivity (K B C D : ℝ) :
    HasDerivAt (fun v => massiveEnergy K B C D 0 v) (K*D+B-C) 0 := by
  have h := log_left_sensitivity K C B D
  convert h using 1
  · funext z
    unfold massiveEnergy
    ring_nf
  · ring

theorem slope_sensitivity (K B C x y : ℝ) :
    HasDerivAt (fun t => K*((x+t)^2+y^2)+B+C) (2*K*x) 0 := by
  have h := ((((((hasDerivAt_id' (0 : ℝ)).const_add x).pow 2).add_const (y^2)).const_mul K).add_const B).add_const C
  convert h using 1
  simp
  ring

theorem affine_difference (o s a b : ℝ) :
    (o+s*a)-(o+s*b) = s*(a-b) := by ring

theorem within_cluster_error (x y c a b : ℝ) :
    (x+c+a)-(y+c+b)-(x-y) = a-b := by ring

theorem across_cluster_error (x y c d a b : ℝ) :
    (x+c+a)-(y+d+b)-(x-y) = (c-d)+(a-b) := by ring

theorem independent_difference_image (r s t : ℝ) (hr : 0 ≤ r) (hs : 0 ≤ s) :
    (∃ a b : ℝ, |a| ≤ r ∧ |b| ≤ s ∧ a-b=t) ↔ |t| ≤ r+s := by
  simp only [abs_le]
  constructor
  · rintro ⟨a,b,ha,hb,h⟩
    constructor <;> linarith
  · intro h
    by_cases ht : t ≤ r-s
    · exact ⟨t+s,s,by constructor <;> linarith,by constructor <;> linarith,by ring⟩
    · exact ⟨r,r-t,by constructor <;> linarith,by constructor <;> linarith,by ring⟩

theorem portfolio_bound (files : Finset ℕ) (baseline : ℕ) (h : baseline ∈ files) :
    files.min' ⟨baseline,h⟩ ≤ baseline := Finset.min'_le files baseline h

end

end PhysCompress
