module

public import PhysCompress.EventOptimization
public import Mathlib.Topology.Order.Compact

@[expose] public section

open Set Filter
open scoped BigOperators Topology

namespace PhysCompress

noncomputable section

variable {ι : Type*} [Fintype ι]

def logObjective (z : LogAllocation ι) : ℝ := ∑ k, z k

omit [Fintype ι] in
theorem uniform_pair_limit (p : ι → NominalParticle) (i j : ι) :
    Tendsto (fun t : ℝ => Real.exp (Real.exp t + Real.exp t) *
      pairQ p i j (fun _ => t)) atBot (𝓝 (separation p i j)) := by
  let f := fun s : ℝ => Real.exp (s + s) *
    ((|(p i).x - (p j).x| + s + s) ^ 2 + (|(p i).y - (p j).y| + s + s) ^ 2)
  have hc : Continuous f := by dsimp [f]; fun_prop
  have h := (hc.continuousAt (x := 0)).tendsto.comp Real.tendsto_exp_atBot
  simpa [Function.comp_def, f, separation, pairQ, angularPolynomial] using h

omit [Fintype ι] in
theorem uniform_pair_eventually_strict (p : ι → NominalParticle) (ε : ℝ) (i j : ι)
    (hε : 0 < ε) (hD : 0 < separation p i j) :
    ∀ᶠ t : ℝ in atBot, pairF p ε i j (fun _ => t) < 0 := by
  have hgap : separation p i j < (1 + ε) * separation p i j := by
    nlinarith only [mul_pos hε hD]
  have h := uniform_pair_limit p i j
  have he : ∀ᶠ t : ℝ in atBot, Real.exp (Real.exp t + Real.exp t) *
      pairQ p i j (fun _ => t) < (1 + ε) * separation p i j := h (Iio_mem_nhds hgap)
  filter_upwards [he] with t ht
  have hl := Real.log_lt_log (mul_pos (Real.exp_pos _) (pairQ_pos p i j _)) ht
  rw [Real.log_mul (Real.exp_ne_zero _) (pairQ_pos p i j _).ne', Real.log_exp] at hl
  exact sub_neg.mpr hl

theorem log_strict_feasible (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (hε : 0 < ε) (hD : Separated p) :
    ∃ z : LogAllocation ι, (∀ i j, i ≠ j → pairF p ε i j z < 0) ∧ ∀ k, z k < cap k := by
  have pairs : ∀ᶠ t : ℝ in atBot, ∀ i j, i ≠ j → pairF p ε i j (fun _ => t) < 0 := by
    rw [Filter.eventually_all]
    intro i
    rw [Filter.eventually_all]
    intro j
    by_cases hij : i = j
    · exact Eventually.of_forall (fun _ h => (h hij).elim)
    · exact (uniform_pair_eventually_strict p ε i j hε (hD i j hij)).mono (fun _ h _ => h)
  have caps : ∀ᶠ t : ℝ in atBot, ∀ k, t < cap k :=
    Filter.eventually_all.mpr (fun k => eventually_lt_atBot (cap k))
  obtain ⟨t, hp, hc⟩ := (pairs.and caps).exists
  exact ⟨fun _ => t, hp, hc⟩

theorem log_objective_continuous : Continuous (logObjective : LogAllocation ι → ℝ) := by
  unfold logObjective
  fun_prop

theorem log_superlevel_compact (p : ι → NominalParticle) (ε : ℝ) (cap z0 : LogAllocation ι) :
    IsCompact {z ∈ LogFeasible p ε cap | logObjective z0 ≤ logObjective z} := by
  classical
  let lower : LogAllocation ι := fun k => logObjective z0 - ∑ j ∈ Finset.univ.erase k, cap j
  apply (isCompact_Icc (a := lower) (b := cap)).of_isClosed_subset
    ((log_feasible_closed p ε cap).inter (isClosed_le continuous_const log_objective_continuous))
  intro z hz
  refine ⟨fun k => ?_, hz.1.2⟩
  have hsum := Finset.sum_erase_add Finset.univ z (Finset.mem_univ k)
  have hc : (∑ j ∈ Finset.univ.erase k, z j) ≤ ∑ j ∈ Finset.univ.erase k, cap j :=
    Finset.sum_le_sum (fun j _ => hz.1.2 j)
  change logObjective z0 - (∑ j ∈ Finset.univ.erase k, cap j) ≤ z k
  have hl := hz.2
  change logObjective z0 ≤ logObjective z at hl
  unfold logObjective at hl ⊢
  linarith

theorem log_global_maximizer (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (hε : 0 < ε) (hD : Separated p) :
    ∃ z ∈ LogFeasible p ε cap, ∀ x ∈ LogFeasible p ε cap, logObjective x ≤ logObjective z := by
  obtain ⟨z0, hp, hc⟩ := log_strict_feasible p ε cap hε hD
  have h0 : z0 ∈ LogFeasible p ε cap :=
    ⟨fun i j h => (hp i j h).le, fun k => (hc k).le⟩
  let S := {z ∈ LogFeasible p ε cap | logObjective z0 ≤ logObjective z}
  have h0S : z0 ∈ S := ⟨h0, le_rfl⟩
  obtain ⟨z, hz, hmax⟩ := (log_superlevel_compact p ε cap z0).exists_isMaxOn
    ⟨z0, h0S⟩ log_objective_continuous.continuousOn
  refine ⟨z, hz.1, fun x hx => ?_⟩
  by_cases h : logObjective z0 ≤ logObjective x
  · exact hmax (show x ∈ S from ⟨hx, h⟩)
  · exact (le_of_not_ge h).trans hz.2

end
end PhysCompress
