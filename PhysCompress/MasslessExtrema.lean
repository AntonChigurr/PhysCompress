module

public import PhysCompress.Perturbations

@[expose] public section

namespace PhysCompress

noncomputable section

def nullPairSq (p t : ChartParticle) (e f : Perturbation) : ℝ :=
  2 * minkowski (reconstructNull p e) (reconstructNull t f)

def nullMinimum (p t : ChartParticle) : ℝ :=
  (p.q * t.q) * Real.exp (-(p.r + t.r)) * angularLower p t

def nullMaximum (p t : ChartParticle) : ℝ :=
  (p.q * t.q) * Real.exp (p.r + t.r) * angularUpper p t

def nullReference (p t : ChartParticle) : ℝ := nullPairSq p t unchanged unchanged

theorem null_pair_formula (p t : ChartParticle) (e f : Perturbation) :
    nullPairSq p t e f = (p.q * t.q) * Real.exp (e.energy + f.energy) * angularSq p t e f := by
  rw [nullPairSq, reconstructNull, reconstructNull, massless_pair_identity, Real.exp_add]
  unfold angularSq
  ring

theorem null_reference_formula (p t : ChartParticle) :
    nullReference p t = (p.q * t.q) * referenceAngular p t := by
  simp [nullReference, null_pair_formula, referenceAngular, unchanged]

theorem null_bounds (p t : ChartParticle) (hp : p.Valid) (ht : t.Valid) (e f : Perturbation)
    (he : p.Admits e) (hf : t.Admits f) :
    nullMinimum p t ≤ nullPairSq p t e f ∧ nullPairSq p t e f ≤ nullMaximum p t := by
  obtain ⟨hel, heu⟩ := abs_le.mp he.1
  obtain ⟨hfl, hfu⟩ := abs_le.mp hf.1
  have hl : Real.exp (-(p.r + t.r)) ≤ Real.exp (e.energy + f.energy) :=
    Real.exp_le_exp.mpr (by linarith)
  have hu : Real.exp (e.energy + f.energy) ≤ Real.exp (p.r + t.r) :=
    Real.exp_le_exp.mpr (add_le_add heu hfu)
  have ha := angular_bounds p t e f he hf
  have hL := (angular_order p t hp ht).1
  have hk := mul_nonneg hp.1.le ht.1.le
  rw [null_pair_formula, nullMinimum, nullMaximum]
  simpa only [← mul_assoc] using
    And.intro (mul_le_mul_of_nonneg_left (mul_le_mul hl ha.1 hL (Real.exp_pos _).le) hk)
      (mul_le_mul_of_nonneg_left (mul_le_mul hu ha.2 (hL.trans ha.1) (Real.exp_pos _).le) hk)

theorem null_attainment (p t : ChartParticle) (hp : p.Valid) (ht : t.Valid) (upper : Bool) :
    ∃ e f : Perturbation, p.Admits e ∧ t.Admits f ∧
      nullPairSq p t e f = if upper then nullMaximum p t else nullMinimum p t := by
  cases upper
  · obtain ⟨e, f, he, hf, eu, fv, ha⟩ := angular_attainment p t hp ht (-p.r) (-t.r)
      (by simp [abs_of_nonneg hp.2.1]) (by simp [abs_of_nonneg ht.2.1]) false
    refine ⟨e, f, he, hf, ?_⟩
    rw [null_pair_formula, eu, fv, ha, ← neg_add]
    rfl
  · obtain ⟨e, f, he, hf, eu, fv, ha⟩ := angular_attainment p t hp ht p.r t.r
      (by simp [abs_of_nonneg hp.2.1]) (by simp [abs_of_nonneg ht.2.1]) true
    exact ⟨e, f, he, hf, by rw [null_pair_formula, eu, fv, ha]; rfl⟩

theorem exp_weighted_dominance (R U L : ℝ) (hR : 0 ≤ R) (hL : 0 ≤ L) (hUL : L ≤ U) :
    U + L ≤ Real.exp R * U + Real.exp (-R) * L := by
  have h1 : 1 ≤ Real.exp R := by simpa using Real.exp_le_exp.mpr hR
  have h2 : 2 ≤ Real.exp R + Real.exp (-R) := by
    linarith [Real.add_one_le_exp R, Real.add_one_le_exp (-R)]
  nlinarith only [mul_nonneg (sub_nonneg.mpr h1) (sub_nonneg.mpr hUL),
    mul_nonneg (sub_nonneg.mpr h2) hL]

theorem null_error_dominance (p t : ChartParticle) (hp : p.Valid) (ht : t.Valid) :
    nullReference p t - nullMinimum p t ≤ nullMaximum p t - nullReference p t := by
  have ho := angular_order p t hp ht
  have hw := exp_weighted_dominance (p.r + t.r) (angularUpper p t) (angularLower p t)
    (add_nonneg hp.2.1 ht.2.1) ho.1 ho.2
  have h := mul_le_mul_of_nonneg_left ((angular_dominance p t).trans hw)
    (mul_nonneg hp.1.le ht.1.le)
  rw [null_reference_formula, nullMinimum, nullMaximum]
  linarith

end
end PhysCompress
