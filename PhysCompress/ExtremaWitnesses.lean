module

public import PhysCompress.RobustCertificate
public import PhysCompress.MassiveExtrema

@[expose] public section

namespace PhysCompress.ExtremaWitnesses

noncomputable section

def probe : ChartParticle := ⟨1, 1, 0, Real.log 2, 1 / 2, 0⟩
def anchor : ChartParticle := ⟨1, 0, 0, 0, 0, 0⟩
def upperShift : Perturbation := ⟨Real.log 2, 1 / 2, 0⟩
def lowerShift : Perturbation := ⟨-Real.log 2, -(1 / 2), 0⟩

theorem witness_log_two_pos : 0 < Real.log 2 := Real.log_pos (by norm_num)
theorem witness_exp_two : Real.exp (Real.log 2) = 2 := Real.exp_log (by norm_num)

theorem probe_valid : probe.Valid ∧ anchor.Valid := by
  norm_num [probe, anchor, ChartParticle.Valid, witness_log_two_pos.le]

theorem probe_shifts :
    probe.Admits upperShift ∧ probe.Admits lowerShift ∧
    upperShift.energy ≠ 0 ∧ upperShift.x ≠ 0 := by
  norm_num [ChartParticle.Admits, probe, upperShift, lowerShift,
    abs_of_nonneg witness_log_two_pos.le, witness_log_two_pos.ne']

theorem probe_exact_values :
    nullReference probe anchor = 1 ∧ nullMaximum probe anchor = 9 / 2 ∧
    nullMinimum probe anchor = 1 / 8 := by
  rw [null_reference_formula]
  norm_num [referenceAngular, angularSq, unchanged, nullMaximum, nullMinimum,
    probe, anchor, angularUpper, angularLower, Real.exp_neg, witness_exp_two]

theorem probe_exact_attainment :
    nullPairSq probe anchor upperShift unchanged = nullMaximum probe anchor ∧
    nullPairSq probe anchor lowerShift unchanged = nullMinimum probe anchor ∧
    0 < nullMaximum probe anchor - nullReference probe anchor ∧
    0 < nullReference probe anchor - nullMinimum probe anchor := by
  rw [probe_exact_values.1, probe_exact_values.2.1, probe_exact_values.2.2]
  simp only [null_pair_formula]
  norm_num [probe, anchor, upperShift, lowerShift, unchanged, angularSq,
    Real.exp_neg, witness_exp_two]

theorem probe_accepted_and_rejected :
    NullRobust probe anchor (7 / 2) ∧ ¬ NullRobust probe anchor 1 := by
  rw [null_robust_iff probe anchor _ probe_valid.1 probe_valid.2,
    null_robust_iff probe anchor _ probe_valid.1 probe_valid.2]
  norm_num [NullCriterion, referenceAngular, angularSq, unchanged, probe, anchor,
    angularUpper, witness_exp_two]

def fullProbe : ChartParticle := ⟨1, 1, 0, Real.log 2, 1 / 2, 1 / 2⟩
def fullAnchor : ChartParticle := ⟨1, 0, 0, Real.log 2, 1 / 2, 1 / 2⟩

theorem all_positive_radii :
    (0 < fullProbe.r ∧ 0 < fullProbe.a ∧ 0 < fullProbe.b ∧
      0 < fullAnchor.r ∧ 0 < fullAnchor.a ∧ 0 < fullAnchor.b) ∧
    NullRobust fullProbe fullAnchor 19 ∧ ¬ NullRobust fullProbe fullAnchor 18 := by
  have hp : fullProbe.Valid := by norm_num [fullProbe, ChartParticle.Valid, witness_log_two_pos.le]
  have ht : fullAnchor.Valid := by norm_num [fullAnchor, ChartParticle.Valid, witness_log_two_pos.le]
  rw [null_robust_iff fullProbe fullAnchor _ hp ht, null_robust_iff fullProbe fullAnchor _ hp ht]
  norm_num [fullProbe, fullAnchor, witness_log_two_pos, NullCriterion, angularUpper,
    referenceAngular, unchanged, angularSq, Real.exp_add, witness_exp_two]

def axial (r a : ℝ) : ChartParticle := ⟨1, 1, 0, r, a, 0⟩

theorem exact_collinearity :
    nullReference (axial (Real.log 2) 0) (axial 0 0) = 0 ∧
      NullRobust (axial (Real.log 2) 0) (axial 0 0) 0 := by
  have hp : (axial (Real.log 2) 0).Valid := by
    norm_num [axial, ChartParticle.Valid, witness_log_two_pos.le]
  have ht : (axial 0 0).Valid := by norm_num [axial, ChartParticle.Valid]
  have hd : referenceAngular (axial (Real.log 2) 0) (axial 0 0) = 0 := by
    norm_num [axial, referenceAngular, angularSq, unchanged]
  rw [null_reference_formula, hd, mul_zero, null_zero_reference_iff _ _ _ hp ht hd]
  norm_num [axial]

theorem collinear_positive_angular_fails (ε : ℝ) :
    referenceAngular (axial (Real.log 2) (1 / 2)) (axial 0 0) = 0 ∧
      ¬ NullRobust (axial (Real.log 2) (1 / 2)) (axial 0 0) ε := by
  have hp : (axial (Real.log 2) (1 / 2)).Valid := by
    norm_num [axial, ChartParticle.Valid, witness_log_two_pos.le]
  have ht : (axial 0 0).Valid := by norm_num [axial, ChartParticle.Valid]
  have hd : referenceAngular (axial (Real.log 2) (1 / 2)) (axial 0 0) = 0 := by
    norm_num [axial, referenceAngular, angularSq, unchanged]
  rw [null_zero_reference_iff _ _ _ hp ht hd]
  exact ⟨hd, by norm_num [axial]⟩

def near (x : ℝ) : ChartParticle := ⟨2, x, 0, 0, 0, 0⟩

theorem near_collinear_massive :
    referenceAngular (near (1 / 100)) (near 0) = 1 / 10000 ∧
    massivePairSq (near (1 / 100)) (near 0) 1 1 unchanged unchanged = 5001 / 2500 ∧
    minkowski (reconstruct (near (1 / 100)) unchanged 1)
      (reconstruct (near (1 / 100)) unchanged 1) = 1 ∧
    minkowski (reconstruct (near 0) unchanged 1) (reconstruct (near 0) unchanged 1) = 1 ∧
    (reconstruct (near (1 / 100)) unchanged 1).px ≠ 0 ∧
    (reconstruct (near 0) unchanged 1).pz ≠ 0 := by
  rw [massive_pair_formula _ _ _ _ _ _ (by norm_num [near]) (by norm_num [near])]
  norm_num [near, referenceAngular, angularSq, unchanged, massiveEnergy,
    reconstruct, momentum, minkowski]

theorem witness_log_four_eq : Real.log 4 = Real.log 2 + Real.log 2 := by
  rw [show (4 : ℝ) = 2 * 2 by norm_num, Real.log_mul (by norm_num) (by norm_num)]

theorem witness_exp_four : Real.exp (Real.log 4) = 4 := Real.exp_log (by norm_num)

theorem axial_massive_valid :
    (axial (Real.log 2) 0).Valid ∧ (axial (Real.log 4) 0).Valid := by
  norm_num [axial, ChartParticle.Valid, witness_log_two_pos.le,
    show 0 ≤ Real.log 4 from (Real.log_pos (by norm_num)).le]

theorem axial_massive_formula (e f : Perturbation)
    (he : (axial (Real.log 2) 0).Admits e) (hf : (axial (Real.log 4) 0).Admits f) :
    massivePairSq (axial (Real.log 2) 0) (axial (Real.log 4) 0) 1 1 e f =
      Real.exp (f.energy - e.energy) + Real.exp (e.energy - f.energy) := by
  have hx : e.x = 0 ∧ f.x = 0 := ⟨by simpa [axial] using he.2.1, by simpa [axial] using hf.2.1⟩
  have hy : e.y = 0 ∧ f.y = 0 := ⟨by simpa [axial] using he.2.2, by simpa [axial] using hf.2.2⟩
  rw [massive_pair_formula _ _ _ _ _ _ (by norm_num [axial]) (by norm_num [axial])]
  norm_num [axial, angularSq, hx.1, hx.2, hy.1, hy.2, massiveEnergy]

theorem massive_noncorner_minimum :
    let z : Perturbation := ⟨-Real.log 2, 0, 0⟩
    (axial (Real.log 2) 0).Admits z ∧ (axial (Real.log 4) 0).Admits z ∧
    -Real.log 4 < z.energy ∧ z.energy < Real.log 4 ∧
    massivePairSq (axial (Real.log 2) 0) (axial (Real.log 4) 0) 1 1 z z =
      massiveMinimum (axial (Real.log 2) 0) (axial (Real.log 4) 0) 1 1 ∧
    massiveMinimum (axial (Real.log 2) 0) (axial (Real.log 4) 0) 1 1 = 2 := by
  let z : Perturbation := ⟨-Real.log 2, 0, 0⟩
  have hl := witness_log_two_pos
  have h₁ : (axial (Real.log 2) 0).Admits z := by
    norm_num [ChartParticle.Admits, axial, z, abs_of_nonneg hl.le]
  have h₂ : (axial (Real.log 4) 0).Admits z := by
    simp [ChartParticle.Admits, axial, z, abs_of_nonneg hl.le, witness_log_four_eq, hl.le]
  have hz : massivePairSq (axial (Real.log 2) 0) (axial (Real.log 4) 0) 1 1 z z = 2 := by
    rw [axial_massive_formula z z h₁ h₂, sub_self, Real.exp_zero]
    norm_num
  have h := massive_physical_extrema _ _ 1 1 axial_massive_valid.1 axial_massive_valid.2
  have hmin := (h.1 z z h₁ h₂).1
  rw [hz] at hmin
  obtain ⟨e, f, he, hf, _, hval⟩ := h.2.2
  rw [axial_massive_formula e f he hf] at hval
  have hlow : 2 ≤ massiveMinimum (axial (Real.log 2) 0) (axial (Real.log 4) 0) 1 1 := by
    linarith [Real.add_one_le_exp (f.energy - e.energy), Real.add_one_le_exp (e.energy - f.energy)]
  refine ⟨h₁, h₂, ?_, ?_, hz.trans (le_antisymm hmin hlow).symm, le_antisymm hmin hlow⟩
  · dsimp [z]; rw [witness_log_four_eq]; linarith
  · dsimp [z]; rw [witness_log_four_eq]; linarith

theorem massive_corners_strictly_above_minimum (u v : ℝ)
    (hu : u = -Real.log 2 ∨ u = Real.log 2) (hv : v = -Real.log 4 ∨ v = Real.log 4) :
    massiveMinimum (axial (Real.log 2) 0) (axial (Real.log 4) 0) 1 1 <
      massiveEnergy 1 1 1 0 u v := by
  rw [massive_noncorner_minimum.2.2.2.2.2]
  rcases hu with rfl | rfl <;> rcases hv with rfl | rfl <;>
    norm_num [massiveEnergy, Real.exp_sub, Real.exp_add, Real.exp_neg, witness_exp_two, witness_exp_four]

theorem massive_loose_strict_gap :
    massiveMaximum (axial (Real.log 2) 0) (axial (Real.log 4) 0) 1 1 = 65 / 8 ∧
    massiveMaximum (axial (Real.log 2) 0) (axial (Real.log 4) 0) 1 1 <
      Real.exp (Real.log 2 + Real.log 4) * (angularUpper (axial (Real.log 2) 0) (axial (Real.log 4) 0) + 1 + 1) := by
  norm_num [massiveMaximum, axial, cornerMaximum, angularUpper, massiveEnergy,
    Real.exp_sub, Real.exp_add, Real.exp_neg, witness_exp_two, witness_exp_four]

theorem scalar_boundary_witnesses :
    (∃ e : ℝ, |e| ≤ 0 ∧ ((-3 : ℝ) + e) ^ 2 = 9) ∧
    (∃ e : ℝ, |e| ≤ 2 ∧ ((-1 : ℝ) + e) ^ 2 = 0) ∧
    (∃ e : ℝ, |e| ≤ 1 ∧ ((0 : ℝ) + e) ^ 2 = 1) := by
  obtain ⟨e, he, hv⟩ := square_interval_min (-3) 0 (by norm_num)
  obtain ⟨f, hf, hw⟩ := square_interval_min (-1) 2 (by norm_num)
  obtain ⟨g, hg, hz⟩ := square_interval_max 0 1 (by norm_num)
  exact ⟨⟨e, he, hv.trans (by norm_num)⟩, ⟨f, hf, hw.trans (by norm_num)⟩,
    ⟨g, hg, hz.trans (by norm_num)⟩⟩

def probeEvent : Fin 2 → ChartParticle := ![fullProbe, fullAnchor]

theorem probe_event_robust :
    EventRobust Finset.univ probeEvent 19 ∧ ¬ EventRobust Finset.univ probeEvent 18 := by
  have hv : ∀ i ∈ (Finset.univ : Finset (Fin 2)), (probeEvent i).Valid := by
    intro i _
    fin_cases i <;> norm_num [probeEvent, fullProbe, fullAnchor, ChartParticle.Valid, witness_log_two_pos.le]
  rw [event_robust_iff _ _ _ hv, event_robust_iff _ _ _ hv]
  constructor
  · intro i _ j _ hij
    fin_cases i <;> fin_cases j <;>
      norm_num [probeEvent, fullProbe, fullAnchor, NullCriterion, angularUpper,
        referenceAngular, angularSq, unchanged, Real.exp_add, witness_exp_two] at *
  · intro h
    have hh := h 0 (Finset.mem_univ _) 1 (Finset.mem_univ _) (by decide)
    norm_num [probeEvent, fullProbe, fullAnchor, NullCriterion, angularUpper,
      referenceAngular, angularSq, unchanged, Real.exp_add, witness_exp_two] at hh

end
end PhysCompress.ExtremaWitnesses
