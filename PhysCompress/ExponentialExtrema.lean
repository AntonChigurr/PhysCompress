module

public import PhysCompress.Perturbations

@[expose] public section

namespace PhysCompress

noncomputable section

def expCurve (α β t : ℝ) : ℝ := α * Real.exp t + β * Real.exp (-t)

def clip (x l h : ℝ) : ℝ := max l (min h x)

def expArgmin (α β l h : ℝ) : ℝ :=
  if α = 0 then h else if β = 0 then l else clip (Real.log (β / α) / 2) l h

theorem exp_curve_difference (α β x y : ℝ) :
    expCurve α β y - expCurve α β x =
      (Real.exp y - Real.exp x) * (α - β / (Real.exp x * Real.exp y)) := by
  unfold expCurve
  rw [Real.exp_neg, Real.exp_neg]
  field_simp [Real.exp_ne_zero]
  ring

theorem exp_curve_increasing_step (α β x y : ℝ) (hxy : x ≤ y)
    (h : β ≤ α * (Real.exp x * Real.exp y)) :
    expCurve α β x ≤ expCurve α β y := by
  have hp := mul_pos (Real.exp_pos x) (Real.exp_pos y)
  have hs := mul_nonneg (sub_nonneg.mpr (Real.exp_le_exp.mpr hxy))
    (sub_nonneg.mpr ((div_le_iff₀ hp).mpr h))
  rwa [← exp_curve_difference, sub_nonneg] at hs

theorem exp_curve_decreasing_step (α β x y : ℝ) (hxy : x ≤ y)
    (h : α * (Real.exp x * Real.exp y) ≤ β) :
    expCurve α β y ≤ expCurve α β x := by
  have hp := mul_pos (Real.exp_pos x) (Real.exp_pos y)
  have hs := mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr (Real.exp_le_exp.mpr hxy))
    (sub_nonpos.mpr ((le_div_iff₀ hp).mpr h))
  rwa [← exp_curve_difference, sub_nonpos] at hs

theorem exp_curve_endpoint (α β l h t : ℝ) (hα : 0 ≤ α) (hlt : l ≤ t) (hth : t ≤ h) :
    expCurve α β t ≤ expCurve α β l ∨ expCurve α β t ≤ expCurve α β h := by
  rcases le_total (α * (Real.exp l * Real.exp t)) β with hb | hb
  · exact Or.inl (exp_curve_decreasing_step α β l t hlt hb)
  · apply Or.inr
    apply exp_curve_increasing_step α β t h hth
    exact hb.trans (mul_le_mul_of_nonneg_left
      (mul_le_mul (Real.exp_le_exp.mpr hlt) (Real.exp_le_exp.mpr hth)
        (Real.exp_pos _).le (Real.exp_pos _).le) hα)

theorem clipped_stationary_minimum (α β l h : ℝ) (hα : 0 < α) (hβ : 0 < β) (hlh : l ≤ h) :
    let z := clip (Real.log (β / α) / 2) l h
    l ≤ z ∧ z ≤ h ∧ ∀ t, l ≤ t → t ≤ h → expCurve α β z ≤ expCurve α β t := by
  let c := Real.log (β / α) / 2
  let z := clip c l h
  have hcrit : α * (Real.exp c * Real.exp c) = β := by
    rw [← Real.exp_add, show c + c = Real.log (β / α) by dsimp [c]; ring,
      Real.exp_log (div_pos hβ hα), mul_comm, div_mul_cancel₀ _ hα.ne']
  have hzl : l ≤ z := le_max_left _ _
  have hzh : z ≤ h := max_le hlh (min_le_left _ _)
  refine ⟨hzl, hzh, ?_⟩
  intro t hlt hth
  rcases lt_trichotomy z t with hz | rfl | hz
  · have hc : c ≤ z := by
      by_contra! hn
      have h' : z < min h c := lt_min (hz.trans_le hth) hn
      exact (not_lt_of_ge (le_max_right l (min h c))) h'
    apply exp_curve_increasing_step α β z t hz.le
    rw [← hcrit]
    exact mul_le_mul_of_nonneg_left (mul_le_mul (Real.exp_le_exp.mpr hc)
      (Real.exp_le_exp.mpr (hc.trans hz.le)) (Real.exp_pos _).le (Real.exp_pos _).le) hα.le
  · rfl
  · have hz' : z = min h c := max_eq_right (by
        by_contra! hn
        have hz0 : z = l := max_eq_left hn.le
        rw [hz0] at hz
        exact (not_lt_of_ge hlt) hz)
    have hc' : z ≤ c := hz'.symm ▸ (min_le_right h c)
    apply exp_curve_decreasing_step α β t z hz.le
    rw [← hcrit]
    exact mul_le_mul_of_nonneg_left (mul_le_mul (Real.exp_le_exp.mpr (hz.le.trans hc'))
      (Real.exp_le_exp.mpr hc') (Real.exp_pos _).le (Real.exp_pos _).le) hα.le

theorem exp_argmin_spec (α β l h : ℝ) (hα : 0 ≤ α) (hβ : 0 ≤ β) (hlh : l ≤ h) :
    let z := expArgmin α β l h
    l ≤ z ∧ z ≤ h ∧ ∀ t, l ≤ t → t ≤ h → expCurve α β z ≤ expCurve α β t := by
  by_cases ha : α = 0
  · simp only [expArgmin, ha, ite_true]
    refine ⟨hlh, le_rfl, fun t _ ht => ?_⟩
    exact exp_curve_decreasing_step 0 β t h ht (by simpa using hβ)
  · by_cases hb : β = 0
    · simp only [expArgmin, ha, hb, ite_false, ite_true]
      refine ⟨le_rfl, hlh, fun t ht _ => ?_⟩
      exact exp_curve_increasing_step α 0 l t ht (by positivity)
    · simpa only [expArgmin, ha, hb, ite_false] using
        clipped_stationary_minimum α β l h (lt_of_le_of_ne hα (Ne.symm ha))
          (lt_of_le_of_ne hβ (Ne.symm hb)) hlh

end
end PhysCompress
