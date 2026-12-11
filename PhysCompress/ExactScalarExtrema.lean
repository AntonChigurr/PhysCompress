module

public import PhysCompress.Geometry

@[expose] public section

namespace PhysCompress

theorem square_interval_bounds (d h e : ℝ) (he : |e| ≤ h) :
    (max 0 (|d| - h)) ^ 2 ≤ (d + e) ^ 2 ∧ (d + e) ^ 2 ≤ (|d| + h) ^ 2 := by
  have hl : max 0 (|d| - h) ≤ |d + e| := by
    apply max_le (abs_nonneg _)
    have ht := abs_add_le (d + e) (-e)
    rw [add_neg_cancel_right, abs_neg] at ht
    linarith
  have hu := (abs_add_le d e).trans (add_le_add_right he _)
  rw [← sq_abs (d + e)]
  exact ⟨pow_le_pow_left₀ (le_max_left _ _) hl _, pow_le_pow_left₀ (abs_nonneg _) hu _⟩

theorem square_interval_min (d h : ℝ) (hh : 0 ≤ h) :
    ∃ e : ℝ, |e| ≤ h ∧ (d + e) ^ 2 = (max 0 (|d| - h)) ^ 2 := by
  by_cases hd : |d| ≤ h
  · exact ⟨-d, by simpa [abs_neg] using hd, by simp [max_eq_left (sub_nonpos.mpr hd)]⟩
  · have hd' : h < |d| := lt_of_not_ge hd
    rw [max_eq_right (sub_nonneg.mpr hd'.le)]
    rcases le_total 0 d with hp | hp
    · exact ⟨-h, by simp [abs_of_nonneg hh], by rw [abs_of_nonneg hp, sub_eq_add_neg]⟩
    · refine ⟨h, by simp [abs_of_nonneg hh], ?_⟩
      rw [abs_of_nonpos hp]
      ring

theorem square_interval_max (d h : ℝ) (hh : 0 ≤ h) :
    ∃ e : ℝ, |e| ≤ h ∧ (d + e) ^ 2 = (|d| + h) ^ 2 := by
  rcases le_total 0 d with hd | hd
  · exact ⟨h, by simp [abs_of_nonneg hh], by rw [abs_of_nonneg hd]⟩
  · refine ⟨-h, by simp [abs_of_nonneg hh], ?_⟩
    rw [abs_of_nonpos hd]
    ring

theorem interval_difference (a b e : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (∃ u v : ℝ, |u| ≤ a ∧ |v| ≤ b ∧ u - v = e) ↔ |e| ≤ a + b := by
  constructor
  · rintro ⟨u, v, hu, hv, rfl⟩
    exact (abs_sub _ _).trans (add_le_add hu hv)
  · intro he
    obtain ⟨hel, heu⟩ := abs_le.mp he
    let u := max (-a) (e - b)
    have hul : -a ≤ u := le_max_left _ _
    have huu : u ≤ a := max_le (by linarith) (by linarith)
    have hvl : -b ≤ u - e := by linarith [le_max_right (-a) (e - b)]
    have hvu : u - e ≤ b := by
      have : u ≤ e + b := max_le (by linarith) (by linarith)
      linarith
    exact ⟨u, u - e, abs_le.mpr ⟨hul, huu⟩, abs_le.mpr ⟨hvl, hvu⟩, by ring⟩

theorem square_extrema_dominance (d h : ℝ) :
    2 * d ^ 2 ≤ (|d| + h) ^ 2 + (max 0 (|d| - h)) ^ 2 := by
  rw [← sq_abs d]
  by_cases hsmall : h ≤ |d|
  · rw [max_eq_right (sub_nonneg.mpr hsmall)]
    nlinarith [sq_nonneg h]
  · rw [max_eq_left (sub_nonpos.mpr (le_of_not_ge hsmall))]
    have hm := mul_nonneg (sub_nonneg.mpr (le_of_not_ge hsmall)) (abs_nonneg d)
    nlinarith [sq_nonneg h, sq_nonneg (|d| - h)]

end PhysCompress
