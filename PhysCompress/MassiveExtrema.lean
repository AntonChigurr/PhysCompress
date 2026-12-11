module

public import PhysCompress.ExponentialExtrema

@[expose] public section

namespace PhysCompress

noncomputable section

def massiveEnergy (K B C d u v : ℝ) : ℝ :=
  K * Real.exp (u + v) * d + B * Real.exp (v - u) + C * Real.exp (u - v)

def massivePairSq (p t : ChartParticle) (m n : ℝ) (e f : Perturbation) : ℝ :=
  2 * minkowski (reconstruct p e m) (reconstruct t f n)

theorem massive_pair_formula (p t : ChartParticle) (m n : ℝ) (e f : Perturbation)
    (hp : 0 < p.q) (ht : 0 < t.q) :
    massivePairSq p t m n e f =
      massiveEnergy (p.q * t.q) (m ^ 2 * t.q / p.q) (n ^ 2 * p.q / t.q)
        (angularSq p t e f) e.energy f.energy := by
  rw [massivePairSq, reconstruct, reconstruct,
    massive_pair_identity _ _ _ _ _ _ _ _
      (mul_ne_zero hp.ne' (Real.exp_ne_zero _)) (mul_ne_zero ht.ne' (Real.exp_ne_zero _))]
  unfold massiveEnergy angularSq
  rw [Real.exp_add, Real.exp_sub, Real.exp_sub]
  field_simp [hp.ne', ht.ne', Real.exp_ne_zero]

theorem massive_angular_monotone (K B C d d' u v : ℝ) (hK : 0 ≤ K) (hdd : d ≤ d') :
    massiveEnergy K B C d u v ≤ massiveEnergy K B C d' u v := by
  unfold massiveEnergy
  linarith [mul_le_mul_of_nonneg_left hdd (mul_nonneg hK (Real.exp_pos _).le :
    0 ≤ K * Real.exp (u + v))]

theorem massive_energy_curve_left (K B C d u v : ℝ) :
    massiveEnergy K B C d u v =
      expCurve (K * d * Real.exp u + B * Real.exp (-u)) (C * Real.exp u) v := by
  simp only [massiveEnergy, expCurve, sub_eq_add_neg, Real.exp_add]
  ring

theorem massive_energy_curve_bottom (K B C d u v : ℝ) :
    massiveEnergy K B C d u v =
      expCurve (K * d * Real.exp v + C * Real.exp (-v)) (B * Real.exp v) u := by
  simp only [massiveEnergy, expCurve, sub_eq_add_neg, Real.exp_add]
  ring

theorem massive_corner_dominates (K B C d r s u v : ℝ)
    (hK : 0 ≤ K) (hB : 0 ≤ B) (hC : 0 ≤ C) (hd : 0 ≤ d)
    (hu : |u| ≤ r) (hv : |v| ≤ s) :
    ∃ i j : ℝ, (i = -r ∨ i = r) ∧ (j = -s ∨ j = s) ∧
      massiveEnergy K B C d u v ≤ massiveEnergy K B C d i j := by
  have chooseU : ∃ i : ℝ, (i = -r ∨ i = r) ∧
      massiveEnergy K B C d u v ≤ massiveEnergy K B C d i v := by
    have h := exp_curve_endpoint (K * d * Real.exp v + C * Real.exp (-v)) (B * Real.exp v)
      (-r) r u (by positivity) (abs_le.mp hu).1 (abs_le.mp hu).2
    rcases h with h | h
    · exact ⟨-r, Or.inl rfl, by simpa only [massive_energy_curve_bottom] using h⟩
    · exact ⟨r, Or.inr rfl, by simpa only [massive_energy_curve_bottom] using h⟩
  obtain ⟨i, hi, hui⟩ := chooseU
  have h := exp_curve_endpoint (K * d * Real.exp i + B * Real.exp (-i)) (C * Real.exp i)
    (-s) s v (by positivity) (abs_le.mp hv).1 (abs_le.mp hv).2
  rcases h with h | h
  · exact ⟨i, -s, hi, Or.inl rfl, hui.trans (by simpa only [massive_energy_curve_left] using h)⟩
  · exact ⟨i, s, hi, Or.inr rfl, hui.trans (by simpa only [massive_energy_curve_left] using h)⟩

def cornerMaximum (K B C d r s : ℝ) : ℝ :=
  max (max (massiveEnergy K B C d (-r) (-s)) (massiveEnergy K B C d (-r) s))
      (max (massiveEnergy K B C d r (-s)) (massiveEnergy K B C d r s))

theorem massive_corner_maximum (K B C d r s : ℝ)
    (hK : 0 ≤ K) (hB : 0 ≤ B) (hC : 0 ≤ C) (hd : 0 ≤ d) :
    (∀ u v, |u| ≤ r → |v| ≤ s → massiveEnergy K B C d u v ≤ cornerMaximum K B C d r s) ∧
    ∃ i j : ℝ, (i = -r ∨ i = r) ∧ (j = -s ∨ j = s) ∧
      massiveEnergy K B C d i j = cornerMaximum K B C d r s := by
  constructor
  · intro u v hu hv
    obtain ⟨i, j, hi, hj, h⟩ := massive_corner_dominates K B C d r s u v hK hB hC hd hu hv
    apply h.trans
    rcases hi with rfl | rfl <;> rcases hj with rfl | rfl
    · exact (le_max_left _ _).trans (le_max_left _ _)
    · exact (le_max_right _ _).trans (le_max_left _ _)
    · exact (le_max_left _ _).trans (le_max_right _ _)
    · exact (le_max_right _ _).trans (le_max_right _ _)
  · unfold cornerMaximum
    rcases max_choice
        (max (massiveEnergy K B C d (-r) (-s)) (massiveEnergy K B C d (-r) s))
        (max (massiveEnergy K B C d r (-s)) (massiveEnergy K B C d r s)) with h | h
    · rw [h]
      rcases max_choice (massiveEnergy K B C d (-r) (-s)) (massiveEnergy K B C d (-r) s) with h | h
      · exact ⟨-r, -s, Or.inl rfl, Or.inl rfl, h.symm⟩
      · exact ⟨-r, s, Or.inl rfl, Or.inr rfl, h.symm⟩
    · rw [h]
      rcases max_choice (massiveEnergy K B C d r (-s)) (massiveEnergy K B C d r s) with h | h
      · exact ⟨r, -s, Or.inr rfl, Or.inl rfl, h.symm⟩
      · exact ⟨r, s, Or.inr rfl, Or.inr rfl, h.symm⟩

theorem massive_lower_boundary_dominates (K B C d r s u v : ℝ)
    (hK : 0 ≤ K) (hd : 0 ≤ d) (hu : |u| ≤ r) (hv : |v| ≤ s) :
    ∃ i j : ℝ, |i| ≤ r ∧ |j| ≤ s ∧ (i = -r ∨ j = -s) ∧
      massiveEnergy K B C d i j ≤ massiveEnergy K B C d u v := by
  obtain ⟨hul, huu⟩ := abs_le.mp hu
  obtain ⟨hvl, hvu⟩ := abs_le.mp hv
  let z := min (u + r) (v + s)
  have hz : 0 ≤ z := le_min (by linarith) (by linarith)
  have hzu : z ≤ u + r := min_le_left _ _
  have hzv : z ≤ v + s := min_le_right _ _
  refine ⟨u - z, v - z, abs_le.mpr ⟨by linarith, by linarith⟩,
    abs_le.mpr ⟨by linarith, by linarith⟩, ?_, ?_⟩
  · rcases min_choice (u + r) (v + s) with h | h
    · exact Or.inl (by change z = u + r at h; linarith)
    · exact Or.inr (by change z = v + s at h; linarith)
  · have hExp := Real.exp_le_exp.mpr (show u - z + (v - z) ≤ u + v by linarith)
    unfold massiveEnergy
    rw [show v - z - (u - z) = v - u by ring, show u - z - (v - z) = u - v by ring]
    linarith [mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hExp hK) hd]

def leftArgmin (K B C d r s : ℝ) : ℝ :=
  expArgmin (K * d * Real.exp (-r) + B * Real.exp r) (C * Real.exp (-r)) (-s) s

def bottomArgmin (K B C d r s : ℝ) : ℝ :=
  expArgmin (K * d * Real.exp (-s) + C * Real.exp s) (B * Real.exp (-s)) (-r) r

def boundaryMinimum (K B C d r s : ℝ) : ℝ :=
  min (massiveEnergy K B C d (-r) (leftArgmin K B C d r s))
      (massiveEnergy K B C d (bottomArgmin K B C d r s) (-s))

theorem massive_boundary_minimum (K B C d r s : ℝ)
    (hK : 0 ≤ K) (hB : 0 ≤ B) (hC : 0 ≤ C) (hd : 0 ≤ d) (hr : 0 ≤ r) (hs : 0 ≤ s) :
    (∀ u v, |u| ≤ r → |v| ≤ s → boundaryMinimum K B C d r s ≤ massiveEnergy K B C d u v) ∧
    ∃ i j : ℝ, |i| ≤ r ∧ |j| ≤ s ∧ (i = -r ∨ j = -s) ∧
      massiveEnergy K B C d i j = boundaryMinimum K B C d r s := by
  have hleft := exp_argmin_spec (K * d * Real.exp (-r) + B * Real.exp r)
    (C * Real.exp (-r)) (-s) s (by positivity) (by positivity) (by linarith)
  have hbottom := exp_argmin_spec (K * d * Real.exp (-s) + C * Real.exp s)
    (B * Real.exp (-s)) (-r) r (by positivity) (by positivity) (by linarith)
  have hlbox : |leftArgmin K B C d r s| ≤ s := abs_le.mpr ⟨hleft.1, hleft.2.1⟩
  have hbbox : |bottomArgmin K B C d r s| ≤ r := abs_le.mpr ⟨hbottom.1, hbottom.2.1⟩
  constructor
  · intro u v hu hv
    obtain ⟨i, j, hi, hj, hb, h⟩ := massive_lower_boundary_dominates K B C d r s u v hK hd hu hv
    apply le_trans _ h
    rcases hb with rfl | rfl
    · apply (min_le_left _ _).trans
      rw [massive_energy_curve_left, massive_energy_curve_left, neg_neg]
      exact hleft.2.2 j (abs_le.mp hj).1 (abs_le.mp hj).2
    · apply (min_le_right _ _).trans
      rw [massive_energy_curve_bottom, massive_energy_curve_bottom, neg_neg]
      exact hbottom.2.2 i (abs_le.mp hi).1 (abs_le.mp hi).2
  · unfold boundaryMinimum
    rcases min_choice (massiveEnergy K B C d (-r) (leftArgmin K B C d r s))
        (massiveEnergy K B C d (bottomArgmin K B C d r s) (-s)) with h | h
    · exact ⟨-r, _, by simp [abs_of_nonneg hr], hlbox, Or.inl rfl, h.symm⟩
    · exact ⟨_, -s, hbbox, by simp [abs_of_nonneg hs], Or.inr rfl, h.symm⟩

def massiveMaximum (p t : ChartParticle) (m n : ℝ) : ℝ :=
  cornerMaximum (p.q * t.q) (m ^ 2 * t.q / p.q) (n ^ 2 * p.q / t.q)
    (angularUpper p t) p.r t.r

def massiveMinimum (p t : ChartParticle) (m n : ℝ) : ℝ :=
  boundaryMinimum (p.q * t.q) (m ^ 2 * t.q / p.q) (n ^ 2 * p.q / t.q)
    (angularLower p t) p.r t.r

theorem massive_physical_extrema (p t : ChartParticle) (m n : ℝ)
    (hp : p.Valid) (ht : t.Valid) :
    (∀ e f, p.Admits e → t.Admits f →
      massiveMinimum p t m n ≤ massivePairSq p t m n e f ∧
      massivePairSq p t m n e f ≤ massiveMaximum p t m n) ∧
    (∃ e f, p.Admits e ∧ t.Admits f ∧
      (e.energy = -p.r ∨ e.energy = p.r) ∧ (f.energy = -t.r ∨ f.energy = t.r) ∧
      massivePairSq p t m n e f = massiveMaximum p t m n) ∧
    (∃ e f, p.Admits e ∧ t.Admits f ∧ (e.energy = -p.r ∨ f.energy = -t.r) ∧
      massivePairSq p t m n e f = massiveMinimum p t m n) := by
  have hK := mul_nonneg hp.1.le ht.1.le
  have hB : 0 ≤ m ^ 2 * t.q / p.q := div_nonneg (mul_nonneg (sq_nonneg m) ht.1.le) hp.1.le
  have hC : 0 ≤ n ^ 2 * p.q / t.q := div_nonneg (mul_nonneg (sq_nonneg n) hp.1.le) ht.1.le
  have hL := angular_order p t hp ht
  have hmax := massive_corner_maximum _ _ _ _ p.r t.r hK hB hC (hL.1.trans hL.2)
  have hmin := massive_boundary_minimum _ _ _ _ p.r t.r hK hB hC hL.1 hp.2.1 ht.2.1
  refine ⟨?_, ?_, ?_⟩
  · intro e f he hf
    have ha := angular_bounds p t e f he hf
    rw [massive_pair_formula p t m n e f hp.1 ht.1]
    exact ⟨(hmin.1 _ _ he.1 hf.1).trans (massive_angular_monotone _ _ _ _ _ _ _ hK ha.1),
      (massive_angular_monotone _ _ _ _ _ _ _ hK ha.2).trans (hmax.1 _ _ he.1 hf.1)⟩
  · obtain ⟨i, j, hi, hj, h⟩ := hmax.2
    have hi' : |i| ≤ p.r := by rcases hi with rfl | rfl <;> simp [abs_of_nonneg hp.2.1]
    have hj' : |j| ≤ t.r := by rcases hj with rfl | rfl <;> simp [abs_of_nonneg ht.2.1]
    obtain ⟨e, f, he, hf, hu, hv, ha⟩ := angular_attainment p t hp ht i j hi' hj' true
    refine ⟨e, f, he, hf, hu.symm ▸ hi, hv.symm ▸ hj, ?_⟩
    rw [massive_pair_formula p t m n e f hp.1 ht.1, hu, hv, ha]
    exact h
  · obtain ⟨i, j, hi, hj, hij, h⟩ := hmin.2
    obtain ⟨e, f, he, hf, hu, hv, ha⟩ := angular_attainment p t hp ht i j hi hj false
    refine ⟨e, f, he, hf, hu.symm ▸ hv.symm ▸ hij, ?_⟩
    rw [massive_pair_formula p t m n e f hp.1 ht.1, hu, hv, ha]
    exact h

end
end PhysCompress
