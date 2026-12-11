module

public import PhysCompress.BitBudget
public import PhysCompress.MassiveGuarantee

@[expose] public section

open scoped BigOperators

namespace PhysCompress.ConvexityWitnesses

noncomputable section

def event : Fin 3 → NominalParticle := ![⟨1, 0, 0⟩, ⟨1, 1, 0⟩, ⟨1, 0, 1⟩]
def small : LogAllocation (Fin 3) := fun _ => Real.log (1 / 1000)
def smaller : LogAllocation (Fin 3) := fun _ => Real.log (1 / 2000)
def large : LogAllocation (Fin 3) := fun _ => 0
def scale : LogAllocation (Fin 3) := fun _ => 3 / 2000

theorem witness_positive_q (i : Fin 3) : 0 < (event i).q := by
  fin_cases i <;> norm_num [event]

theorem witness_separated : Separated event := by
  intro i j h
  fin_cases i <;> fin_cases j <;> norm_num [event, separation] at *

theorem small_energy_exponential :
    Real.exp (1 / 1000 + 1 / 1000 : ℝ) ≤ 101 / 100 := by
  have hp : 0 < (101 / 100 : ℝ) := by norm_num
  have h := Real.add_one_le_exp (-Real.log (101 / 100))
  rw [Real.exp_neg, Real.exp_log hp] at h
  have he : (1 / 1000 + 1 / 1000 : ℝ) ≤ Real.log (101 / 100) := by
    norm_num at h ⊢
    linarith
  simpa only [Real.exp_log hp] using Real.exp_le_exp.mpr he

theorem small_feasible : small ∈ LogFeasible event (1 / 20) large := by
  constructor
  · intro i j hij
    apply (pairF_criterion event _ i j small (by norm_num) (witness_separated i j hij)).mpr
    unfold NullCriterion
    rw [allocate_reference, ← pairQ_eq_angularUpper]
    change Real.exp (Real.exp (Real.log (1 / 1000)) + Real.exp (Real.log (1 / 1000))) *
      pairQ event i j small ≤ (1 + 1 / 20) * separation event i j
    rw [Real.exp_log (by norm_num : (0 : ℝ) < 1 / 1000)]
    apply (mul_le_mul_of_nonneg_right small_energy_exponential (pairQ_pos event i j small).le).trans
    fin_cases i <;> fin_cases j <;>
      norm_num [pairQ, event, small, angularPolynomial, separation,
        Real.exp_log (by norm_num : (0 : ℝ) < 1 / 1000)] at *
  · intro k
    change Real.log (1 / 1000) ≤ 0
    exact Real.log_nonpos (by norm_num) (by norm_num)

theorem small_positive_physical :
    (∀ k, 0 < Real.exp (small k)) ∧ (1 / 100 : ℝ) < 1 / 20 ∧ (1 / 20 : ℝ) < 1 / 10 ∧
      EventRobust Finset.univ (allocate event small) (1 / 20) :=
  ⟨fun _ => Real.exp_pos _, by norm_num, by norm_num,
    ((log_feasible_physical event _ large small witness_positive_q witness_separated (by norm_num)).mp
      small_feasible).2⟩

theorem large_not_physical :
    ¬ EventRobust Finset.univ (allocate event large) (1 / 20) := by
  intro h
  have hh := (event_robust_iff _ _ _ (fun i _ => allocate_valid event large i (witness_positive_q i))).mp h
    0 (Finset.mem_univ _) 1 (Finset.mem_univ _) (by decide)
  unfold NullCriterion at hh
  rw [allocate_reference, ← pairQ_eq_angularUpper] at hh
  have hp : 1 ≤ Real.exp (Real.exp (large (0, 0)) + Real.exp (large (1, 0))) := by
    rw [← Real.exp_zero]
    exact Real.exp_le_exp.mpr (by positivity)
  have h := (mul_le_mul_of_nonneg_right hp (pairQ_pos event 0 1 large).le).trans hh
  norm_num [event, pairQ, angularPolynomial, large, separation] at h

theorem distinct_feasible_midpoint :
    small ≠ smaller ∧ smaller ∈ LogFeasible event (1 / 20) large ∧
      ((1 / 2 : ℝ) • small + (1 / 2 : ℝ) • smaller) ∈ LogFeasible event (1 / 20) large := by
  have hlt : ∀ k, smaller k < small k :=
    fun _ => Real.log_lt_log (by norm_num) (by norm_num)
  have hh := log_feasible_downward event (1 / 20) large smaller small witness_separated
    (by norm_num) (fun k => (hlt k).le) small_feasible
  exact ⟨fun eq => (ne_of_lt (hlt (0, 0))) (congrFun eq (0, 0)).symm, hh,
    log_feasible_convex event _ large small_feasible hh (by norm_num) (by norm_num) (by norm_num)⟩

theorem concrete_log_physical_match :
    (pairF event (1 / 20) 0 1 small ≤ 0 ↔
      NullCriterion (allocate event small 0) (allocate event small 1) (1 / 20)) ∧
      pairF event (1 / 20) 0 1 small ≤ 0 := by
  exact ⟨pairF_criterion event _ 0 1 small (by norm_num) (witness_separated _ _ (by decide)),
    small_feasible.1 0 1 (by decide)⟩

def coincident (_ : Fin 2) : NominalParticle := ⟨1, 0, 0⟩

theorem coincident_excludes_positive_logs (z : LogAllocation (Fin 2)) (ε : ℝ) :
    separation coincident 0 1 = 0 ∧
      ¬ NullRobust (allocate coincident z 0) (allocate coincident z 1) ε := by
  have hD : separation coincident 0 1 = 0 := by norm_num [separation, coincident]
  refine ⟨hD, ?_⟩
  rw [null_zero_reference_iff _ _ _ (allocate_valid coincident z 0 (by norm_num [coincident]))
    (allocate_valid coincident z 1 (by norm_num [coincident])) (by rw [allocate_reference, hD])]
  exact fun h => (Real.exp_pos (z (0, 1))).ne' h.1

theorem witness_scale_pos (k : Fin 3 × Fin 3) : 0 < scale k := by norm_num [scale]

theorem witness_scale_cap (k : Fin 3 × Fin 3) : small k ≤ Real.log (scale k) :=
  (Real.log_lt_log (by norm_num) (by norm_num [scale])).le

theorem small_bit_interval (k : Fin 3 × Fin 3) :
    0 < modelBit (scale k) (small k) ∧ modelBit (scale k) (small k) < 1 := by
  have he : Real.exp (small k) = 1 / 1000 := Real.exp_log (by norm_num)
  rw [modelBit, he]
  have hr : scale k / (1 / 1000) = 3 / 2 := by norm_num [scale]
  rw [hr]
  refine ⟨div_pos (Real.log_pos (by norm_num)) log_two_positive, ?_⟩
  rw [div_lt_iff₀ log_two_positive, one_mul]
  exact Real.log_lt_log (by norm_num) (by norm_num)

theorem genuine_rounding :
    (∀ k, roundedBits scale small k = 1) ∧
      modelBudget scale small < (integerCost (roundedBits scale small) : ℝ) ∧
      EventRobust Finset.univ (allocate event (integerLogs scale (roundedBits scale small))) (1 / 20) ∧
      (∀ z ∈ LogFeasible event (1 / 20) small, logObjective z ≤ logObjective small) := by
  have hd : small ∈ LogFeasible event (1 / 20) small := ⟨small_feasible.1, fun _ => le_rfl⟩
  have hb (k : Fin 3 × Fin 3) : roundedBits scale small k = 1 := by
    have h : (⌈modelBit (scale k) (small k)⌉ : ℤ) = 1 :=
      Int.ceil_eq_iff.mpr (show ((1 : ℤ) : ℝ) - 1 < modelBit (scale k) (small k) ∧
        modelBit (scale k) (small k) ≤ ((1 : ℤ) : ℝ) by
      simpa using And.intro (small_bit_interval k).1 (small_bit_interval k).2.le)
    unfold roundedBits
    rw [show (⌈modelBit (scale k) (small k)⌉ : ℤ) = 1 from h]
    rfl
  refine ⟨hb, ?_, (rounding_preserves event _ small scale small witness_positive_q witness_separated
    (by norm_num) witness_scale_pos witness_scale_cap hd).2.2, ?_⟩
  · unfold modelBudget integerCost
    push_cast
    exact Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty (fun k _ => by
      rw [hb k]
      simpa using (small_bit_interval k).2)
  · intro z hz
    exact Finset.sum_le_sum fun k _ => hz.2 k

def massiveWitness : LogAllocation (Fin 2) :=
  fun k => if k.2 = 0 then Real.log (11 / 10) else Real.log (1 / 100)

theorem massive_strict_witness :
    massiveWitness ∈ mixedDomain ∧
    mixedImproved coincident (fun _ => 1) (1 / 20) 0 1 massiveWitness ∧
    ¬ mixedOld coincident (fun _ => 1) (1 / 20) 0 1 massiveWitness := by
  have he : Real.exp (Real.log (11 / 10)) = 11 / 10 := Real.exp_log (by norm_num)
  have ha : Real.exp (Real.log (1 / 100)) = 1 / 100 := Real.exp_log (by norm_num)
  refine ⟨fun i => ?_, ⟨fun s t => ?_, ?_⟩, ?_⟩
  · exact Real.log_pos (by norm_num)
  · cases s <;> cases t <;>
      norm_num [mixedCorner, massiveEnergy, radiusSign, massiveWitness, massiveReference,
        massiveK, massiveB, massiveC, coincident, pairQ, angularPolynomial, separation,
        Real.exp_add, Real.exp_sub, Real.exp_neg, he, ha]
  · norm_num [mixedLowerLoss, angularLoss, massiveReference, massiveK, massiveB, massiveC,
      separation, coincident]
  · norm_num [mixedOld, massiveWitness, massiveReference, massiveK, massiveB, massiveC,
      separation, coincident, pairQ, angularPolynomial, Real.exp_add, he, ha]

theorem massive_strict_inclusion :
    {z ∈ mixedDomain | mixedOld coincident (fun _ => 1) (1 / 20) 0 1 z} ⊂
      {z ∈ mixedDomain | mixedImproved coincident (fun _ => 1) (1 / 20) 0 1 z} := by
  apply lt_of_le_of_ne
  · intro z hz
    exact ⟨hz.1, mixed_old_implies_improved coincident _ _ _ _ z
      (by norm_num [coincident]) (by norm_num [coincident])
      (hz.1 0).le (hz.1 1).le hz.2⟩
  · intro h
    have hm : massiveWitness ∈
        {z ∈ mixedDomain | mixedImproved coincident (fun _ => 1) (1 / 20) 0 1 z} :=
      ⟨massive_strict_witness.1, massive_strict_witness.2.1⟩
    rw [← h] at hm
    exact massive_strict_witness.2.2 hm.2

end
end PhysCompress.ConvexityWitnesses
