module

public import PhysCompress.KKT

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

def pairOnly (mult : PairIndex ι → ℝ) : OptConstraint ι → ℝ := Sum.elim mult (fun _ => 0)

def optimizerLower (cap z : LogAllocation ι) (k : ι × Fin 3) : ℝ :=
  logObjective z - ∑ j ∈ Finset.univ.erase k, cap j

def gapUpper (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι)
    (mult : PairIndex ι → ℝ) : ℝ :=
  let g := lagrangianGradient p (pairOnly mult) z
  lagrangian p ε cap (pairOnly mult) z +
    ∑ k, max (g k * (optimizerLower cap z k - z k)) (g k * (cap k - z k))

theorem optimizer_box (p : ι → NominalParticle) (ε : ℝ) (cap z opt : LogAllocation ι)
    (hz : z ∈ LogFeasible p ε cap) (ho : IsLogMax p ε cap opt) (k : ι × Fin 3) :
    optimizerLower cap z k ≤ opt k ∧ opt k ≤ cap k := by
  refine ⟨?_,ho.1.2 k⟩
  have hsum := Finset.sum_erase_add Finset.univ opt (Finset.mem_univ k)
  have hc : (∑ j ∈ Finset.univ.erase k, opt j) ≤ ∑ j ∈ Finset.univ.erase k, cap j :=
    Finset.sum_le_sum fun j _ => ho.1.2 j
  have hl := ho.2 z hz
  unfold optimizerLower logObjective at *
  linarith only [hsum,hc,hl]

theorem box_linear_bound (g l u z x : ℝ) (hl : l ≤ x) (hu : x ≤ u) :
    g * (x-z) ≤ max (g*(l-z)) (g*(u-z)) := by
  rcases le_total 0 g with hg | hg
  · exact (mul_le_mul_of_nonneg_left (sub_le_sub_right hu z) hg).trans (le_max_right _ _)
  · exact (mul_le_mul_of_nonpos_left (sub_le_sub_right hl z) hg).trans (le_max_left _ _)

theorem certified_objective_gap (p : ι → NominalParticle) (ε : ℝ) (cap z opt : LogAllocation ι)
    (mult : PairIndex ι → ℝ) (hmult_pos : ∀ i, 0 ≤ mult i)
    (hz : z ∈ LogFeasible p ε cap) (ho : IsLogMax p ε cap opt) :
    0 ≤ logObjective opt - logObjective z ∧
    logObjective opt - logObjective z ≤ gapUpper p ε cap z mult - logObjective z := by
  have hmult (c : OptConstraint ι) : 0 ≤ pairOnly mult c := by cases c <;> simp [pairOnly,hmult_pos]
  have hf := lagrangian_dominates_feasible p ε cap opt (pairOnly mult) hmult ho.1
  have hsup := lagrangian_supporting p ε cap z opt (pairOnly mult) hmult
  have hbox := Finset.sum_le_sum (s := Finset.univ) (fun k _ =>
    box_linear_bound (lagrangianGradient p (pairOnly mult) z k) (optimizerLower cap z k)
      (cap k) (z k) (opt k) (optimizer_box p ε cap z opt hz ho k).1 (optimizer_box p ε cap z opt hz ho k).2)
  refine ⟨sub_nonneg.mpr (ho.2 z hz),?_⟩
  dsimp only [gapUpper]
  unfold allocationDot at hsup
  exact sub_le_sub_right (hf.trans (hsup.trans (add_le_add_right hbox _))) _

theorem certified_model_gap (p : ι → NominalParticle) (ε : ℝ) (cap scale z opt : LogAllocation ι)
    (mult : PairIndex ι → ℝ) (hmult_pos : ∀ i, 0 ≤ mult i) (hs : ∀ k, 0 < scale k)
    (hz : z ∈ LogFeasible p ε cap) (ho : IsLogMax p ε cap opt) :
    0 ≤ modelBudget scale z - modelBudget scale opt ∧
    modelBudget scale z - modelBudget scale opt ≤
      (gapUpper p ε cap z mult - logObjective z) / Real.log 2 := by
  have h := certified_objective_gap p ε cap z opt mult hmult_pos hz ho
  have he : modelBudget scale z - modelBudget scale opt =
      (logObjective opt - logObjective z) / Real.log 2 := by
    rw [modelBudget_formula scale z hs,modelBudget_formula scale opt hs,sub_div]
    ring
  rw [he]
  exact ⟨div_nonneg h.1 log_two_positive.le,
    (div_le_div_iff_of_pos_right log_two_positive).mpr h.2⟩

theorem certified_rounding_gap [Nonempty ι] (p : ι → NominalParticle) (ε : ℝ)
    (cap scale z opt : LogAllocation ι) (mult : PairIndex ι → ℝ) (hmult_pos : ∀ i, 0 ≤ mult i)
    (hε : 0 < 1+ε) (hD : Separated p) (hs : ∀ k, 0 < scale k)
    (hc : ∀ k, cap k ≤ Real.log (scale k)) (hz : z ∈ LogFeasible p ε cap)
    (ho : IsLogMax p ε cap opt) :
    ∃ b, integerLogs scale b ∈ LogFeasible p ε cap ∧
      (∀ a, integerLogs scale a ∈ LogFeasible p ε cap → integerCost b ≤ integerCost a) ∧
      0 ≤ (integerCost (roundedBits scale z) : ℝ) - integerCost b ∧
      (integerCost (roundedBits scale z) : ℝ) - integerCost b <
        (gapUpper p ε cap z mult - logObjective z) / Real.log 2 + (Fintype.card ι * 3 : ℕ) := by
  have hzc : ∀ k, z k ≤ Real.log (scale k) := fun k => (hz.2 k).trans (hc k)
  have hround := log_feasible_downward p ε cap _ z hD hε (rounded_logs_le scale z hs hzc) hz
  obtain ⟨b,hb,hm⟩ := integer_optimum_exists p ε cap scale ⟨_,hround⟩
  have hcost := (budget_order_iff scale (integerLogs scale b) opt hs).mpr (ho.2 _ hb)
  rw [← integer_budget_eq scale b hs] at hcost
  have hr := rounding_strict_error scale z hs hzc
  have hg := (certified_model_gap p ε cap scale z opt mult hmult_pos hs hz ho).2
  exact ⟨b,hb,hm,sub_nonneg.mpr (by exact_mod_cast hm _ hround),by linarith only [hcost,hr,hg]⟩

end
end PhysCompress
