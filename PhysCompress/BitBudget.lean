module

public import PhysCompress.Existence

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

variable {ι : Type*} [Fintype ι]

def modelBit (s t : ℝ) : ℝ := Real.log (s / Real.exp t) / Real.log 2

def modelBudget (scale z : LogAllocation ι) : ℝ := ∑ k, modelBit (scale k) (z k)

def roundedBits (scale z : LogAllocation ι) (k : ι × Fin 3) : ℕ :=
  (⌈modelBit (scale k) (z k)⌉ : ℤ).toNat

def integerLogs (scale : LogAllocation ι) (b : (ι × Fin 3) → ℕ) : LogAllocation ι :=
  fun k => Real.log (scale k) - (b k : ℝ) * Real.log 2

def integerCost (b : (ι × Fin 3) → ℕ) : ℕ := ∑ k, b k

theorem log_two_positive : 0 < Real.log 2 := Real.log_pos (by norm_num)

theorem modelBit_formula (s t : ℝ) (hs : 0 < s) :
    modelBit s t = (Real.log s - t) / Real.log 2 := by
  rw [modelBit, Real.log_div hs.ne' (Real.exp_ne_zero _), Real.log_exp]

theorem modelBudget_formula (scale z : LogAllocation ι) (hs : ∀ k, 0 < scale k) :
    modelBudget scale z = (∑ k, Real.log (scale k) / Real.log 2) - logObjective z / Real.log 2 := by
  unfold modelBudget logObjective
  simp_rw [modelBit_formula _ _ (hs _), sub_div, Finset.sum_sub_distrib, Finset.sum_div]

theorem budget_order_iff (scale x y : LogAllocation ι) (hs : ∀ k, 0 < scale k) :
    modelBudget scale y ≤ modelBudget scale x ↔ logObjective x ≤ logObjective y := by
  rw [modelBudget_formula scale y hs, modelBudget_formula scale x hs, sub_le_sub_iff_left]
  exact div_le_div_iff_of_pos_right log_two_positive

theorem continuous_optimum_iff (p : ι → NominalParticle) (ε : ℝ) (cap scale z : LogAllocation ι)
    (hs : ∀ k, 0 < scale k) :
    (z ∈ LogFeasible p ε cap ∧ ∀ x ∈ LogFeasible p ε cap, logObjective x ≤ logObjective z) ↔
      (z ∈ LogFeasible p ε cap ∧ ∀ x ∈ LogFeasible p ε cap, modelBudget scale z ≤ modelBudget scale x) := by
  constructor
  · rintro ⟨hz, h⟩
    exact ⟨hz, fun x hx => (budget_order_iff scale x z hs).mpr (h x hx)⟩
  · rintro ⟨hz, h⟩
    exact ⟨hz, fun x hx => (budget_order_iff scale x z hs).mp (h x hx)⟩

theorem modelBit_nonneg (s t : ℝ) (hs : 0 < s) (hcap : t ≤ Real.log s) :
    0 ≤ modelBit s t := by
  rw [modelBit_formula s t hs]
  exact div_nonneg (sub_nonneg.mpr hcap) log_two_positive.le

omit [Fintype ι] in
theorem roundedBits_interval (scale z : LogAllocation ι) (k : ι × Fin 3)
    (hs : 0 < scale k) (hcap : z k ≤ Real.log (scale k)) :
    modelBit (scale k) (z k) ≤ (roundedBits scale z k : ℝ) ∧
    (roundedBits scale z k : ℝ) < modelBit (scale k) (z k) + 1 := by
  have h := Int.ceil_nonneg (modelBit_nonneg _ _ hs hcap)
  have hc : (roundedBits scale z k : ℝ) = (⌈modelBit (scale k) (z k)⌉ : ℤ) := by
    exact_mod_cast Int.toNat_of_nonneg h
  rw [hc]
  exact ⟨Int.le_ceil _, Int.ceil_lt_add_one _⟩

omit [Fintype ι] in
theorem integerLogs_modelBit (scale : LogAllocation ι) (b : (ι × Fin 3) → ℕ)
    (k : ι × Fin 3) (hs : 0 < scale k) :
    modelBit (scale k) (integerLogs scale b k) = (b k : ℝ) := by
  rw [modelBit_formula _ _ hs]
  simp [integerLogs, log_two_positive.ne']

omit [Fintype ι] in
theorem rounded_logs_le (scale z : LogAllocation ι) (hs : ∀ k, 0 < scale k)
    (hz : ∀ k, z k ≤ Real.log (scale k)) : integerLogs scale (roundedBits scale z) ≤ z := by
  intro k
  have h := (roundedBits_interval scale z k (hs k) (hz k)).1
  rw [modelBit_formula _ _ (hs k), div_le_iff₀ log_two_positive] at h
  unfold integerLogs
  linarith

theorem rounding_preserves [DecidableEq ι] (p : ι → NominalParticle) (ε : ℝ)
    (cap scale z : LogAllocation ι) (hq : ∀ i, 0 < (p i).q) (hD : Separated p)
    (hε : 0 < 1 + ε) (hs : ∀ k, 0 < scale k)
    (hc : ∀ k, cap k ≤ Real.log (scale k)) (hz : z ∈ LogFeasible p ε cap) :
    let y := integerLogs scale (roundedBits scale z)
    (∀ k, Real.exp (y k) ≤ Real.exp (z k)) ∧
    (∀ k, y k ≤ cap k) ∧ EventRobust Finset.univ (allocate p y) ε := by
  have hy := rounded_logs_le scale z hs (fun k => (hz.2 k).trans (hc k))
  have hf := log_feasible_downward p ε cap _ z hD hε hy hz
  exact ⟨fun k => Real.exp_le_exp.mpr (hy k), (log_feasible_physical p ε cap _ hq hD hε).mp hf⟩

theorem integer_budget_eq (scale : LogAllocation ι) (b : (ι × Fin 3) → ℕ)
    (hs : ∀ k, 0 < scale k) :
    (integerCost b : ℝ) = modelBudget scale (integerLogs scale b) := by
  unfold integerCost modelBudget
  push_cast
  simp_rw [integerLogs_modelBit _ _ _ (hs _)]

theorem rounding_strict_error [Nonempty ι] (scale z : LogAllocation ι)
    (hs : ∀ k, 0 < scale k) (hz : ∀ k, z k ≤ Real.log (scale k)) :
    (integerCost (roundedBits scale z) : ℝ) <
      modelBudget scale z + (Fintype.card ι * 3 : ℕ) := by
  have h : (∑ k : ι × Fin 3, (roundedBits scale z k : ℝ)) <
      ∑ k : ι × Fin 3, (modelBit (scale k) (z k) + 1) :=
    Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty
      (fun k _ => (roundedBits_interval scale z k (hs k) (hz k)).2)
  simpa [integerCost, modelBudget, Finset.sum_add_distrib, Fintype.card_prod] using h

theorem integer_optimum_exists (p : ι → NominalParticle) (ε : ℝ) (cap scale : LogAllocation ι)
    (hex : ∃ b : (ι × Fin 3) → ℕ, integerLogs scale b ∈ LogFeasible p ε cap) :
    ∃ b, integerLogs scale b ∈ LogFeasible p ε cap ∧
      ∀ a, integerLogs scale a ∈ LogFeasible p ε cap → integerCost b ≤ integerCost a := by
  classical
  have h : ∃ n : ℕ, ∃ b : (ι × Fin 3) → ℕ, integerLogs scale b ∈ LogFeasible p ε cap ∧
      integerCost b = n := by
    obtain ⟨b, hb⟩ := hex
    exact ⟨integerCost b, b, hb, rfl⟩
  obtain ⟨b, hb, hc⟩ := Nat.find_spec h
  exact ⟨b, hb, fun a ha => hc ▸ Nat.find_min' h ⟨a, ha, rfl⟩⟩

theorem rounding_vs_integer_optimum [Nonempty ι] (p : ι → NominalParticle) (ε : ℝ)
    (cap scale z : LogAllocation ι) (hD : Separated p) (hε : 0 < 1 + ε)
    (hs : ∀ k, 0 < scale k) (hc : ∀ k, cap k ≤ Real.log (scale k))
    (hz : z ∈ LogFeasible p ε cap)
    (hopt : ∀ x ∈ LogFeasible p ε cap, logObjective x ≤ logObjective z) :
    ∃ b, integerLogs scale b ∈ LogFeasible p ε cap ∧
      (∀ a, integerLogs scale a ∈ LogFeasible p ε cap → integerCost b ≤ integerCost a) ∧
      integerCost b ≤ integerCost (roundedBits scale z) ∧
      integerCost (roundedBits scale z) < integerCost b + Fintype.card ι * 3 := by
  have hz' : ∀ k, z k ≤ Real.log (scale k) := fun k => (hz.2 k).trans (hc k)
  have hy := log_feasible_downward p ε cap _ z hD hε (rounded_logs_le scale z hs hz') hz
  obtain ⟨b, hb, hbopt⟩ := integer_optimum_exists p ε cap scale ⟨_, hy⟩
  have hm := (budget_order_iff scale (integerLogs scale b) z hs).mpr (hopt _ hb)
  rw [← integer_budget_eq scale b hs] at hm
  have ht := (rounding_strict_error scale z hs hz').trans_le
    (add_le_add_left hm (↑(Fintype.card ι * 3) : ℝ))
  exact ⟨b, hb, hbopt, hbopt _ hy, by exact_mod_cast ht⟩

end
end PhysCompress
