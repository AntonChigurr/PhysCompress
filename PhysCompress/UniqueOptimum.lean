module

public import PhysCompress.OptimizationConstraints
public import PhysCompress.BitBudget

@[expose] public section

open Set Filter
open scoped BigOperators Topology

namespace PhysCompress

noncomputable section

variable {ι : Type*} [Fintype ι]

def IsLogMax (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι) : Prop :=
  z ∈ LogFeasible p ε cap ∧ ∀ y ∈ LogFeasible p ε cap, logObjective y ≤ logObjective z

theorem logObjective_blend (x y : LogAllocation ι) (a b : ℝ) :
    logObjective (a • x + b • y) = a * logObjective x + b * logObjective y := by
  simp only [logObjective, Finset.mul_sum, ← Finset.sum_add_distrib]
  rfl

theorem objective_bump [DecidableEq ι] (z : LogAllocation ι) (k : ι × Fin 3) (d : ℝ) :
    logObjective (z + d • coordinateUnit k) = logObjective z + d := by
  have h : logObjective (coordinateUnit k) = 1 := by
    simp [logObjective, coordinateUnit, eq_comm]
  simpa only [one_smul, one_mul, h, mul_one] using logObjective_blend z (coordinateUnit k) 1 d

theorem log_maximizer_unique [DecidableEq ι] (p : ι → NominalParticle) (ε : ℝ) (cap x y : LogAllocation ι)
    (hD : Separated p) (hx : IsLogMax p ε cap x) (hy : IsLogMax p ε cap y) : x = y := by
  classical
  by_contra hxy
  obtain ⟨k, hk⟩ : ∃ k, x k ≠ y k := by
    by_contra! h
    exact hxy (funext h)
  let m : LogAllocation ι := (1/2 : ℝ) • x + (1/2 : ℝ) • y
  have hm : m ∈ LogFeasible p ε cap :=
    log_feasible_convex p ε cap hx.1 hy.1 (by norm_num) (by norm_num) (by norm_num)
  have hobj : logObjective m = logObjective x := by
    have eq := le_antisymm (hx.2 y hy.1) (hy.2 x hx.1)
    dsimp [m]
    rw [logObjective_blend, eq]
    ring
  let bump := fun t : ℝ => m + t • coordinateUnit k
  have hb0 : bump 0 = m := by simp [bump]
  have hbcont : Continuous bump := continuous_const.add (continuous_id.smul continuous_const)
  have stable (c : OptConstraint ι) :
      ∀ᶠ t in 𝓝 (0 : ℝ), constraintValue p ε cap c (bump t) ≤ 0 := by
    have strict (h : constraintValue p ε cap c m < 0) :
        ∀ᶠ t in 𝓝 (0 : ℝ), constraintValue p ε cap c (bump t) ≤ 0 := by
      have hc := ((constraint_continuous p ε cap c).comp hbcont).continuousAt (x := 0)
      exact Filter.Eventually.mono (hc (Iio_mem_nhds (by simpa only [Function.comp_apply,hb0] using h)))
        (fun _ ht => le_of_lt ht)
    rcases c with ij | l
    · by_cases h : k.1 = ij.val.1 ∨ k.1 = ij.val.2
      · apply strict
        have hd : ¬ PairAgrees x y ij.val.1 ij.val.2 := by
          intro hh
          rcases h with h | h
          · apply hk
            exact (congrArg (fun i => x (i,k.2)) h).trans
              ((hh k.2).1.trans (congrArg (fun i => y (i,k.2)) h).symm)
          · apply hk
            exact (congrArg (fun i => x (i,k.2)) h).trans
              ((hh k.2).2.trans (congrArg (fun i => y (i,k.2)) h).symm)
        exact (pairF_directional_strict p ε _ _ (hD _ _ ij.property) x y _ _
          (by norm_num) (by norm_num) (by norm_num) hd).trans_le
          (add_nonpos (mul_nonpos_of_nonneg_of_nonpos (by norm_num) (hx.1.1 _ _ ij.property))
            (mul_nonpos_of_nonneg_of_nonpos (by norm_num) (hy.1.1 _ _ ij.property)))
      · push Not at h
        refine Eventually.of_forall fun t => ?_
        change pairF p ε ij.val.1 ij.val.2 (bump t) ≤ 0
        rw [pairF_local_congr p ε _ _ (bump t) m]
        · exact hm.1 _ _ ij.property
        · intro a
          have h₁ : (ij.val.1,a) ≠ k := fun he => h.1 (congrArg Prod.fst he).symm
          have h₂ : (ij.val.2,a) ≠ k := fun he => h.2 (congrArg Prod.fst he).symm
          simp [bump,coordinateUnit,h₁,h₂]
    · by_cases hl : l = k
      · subst l
        apply strict
        change (1/2 : ℝ)*x k + (1/2 : ℝ)*y k - cap k < 0
        rcases lt_or_gt_of_ne hk with h | h <;> linarith only [h,hx.1.2 k,hy.1.2 k]
      · refine Eventually.of_forall fun t => ?_
        change (bump t) l - cap l ≤ 0
        simpa [bump,coordinateUnit,hl] using sub_nonpos.mpr (hm.2 l)
  have hev : ∀ᶠ t in 𝓝 (0 : ℝ), ∀ c : OptConstraint ι, constraintValue p ε cap c (bump t) ≤ 0 :=
    Filter.eventually_all.mpr stable
  obtain ⟨r, hr, hall⟩ := Metric.eventually_nhds_iff.mp hev
  have hf := (feasible_iff_constraints p ε cap _).mpr
    (hall (show dist (r/2) (0 : ℝ) < r by rw [Real.dist_eq, sub_zero, abs_of_pos (by positivity)]; linarith))
  have hmax := hx.2 _ hf
  change logObjective (m + (r/2) • coordinateUnit k) ≤ _ at hmax
  rw [objective_bump,hobj] at hmax
  linarith

theorem exists_unique_log_maximizer [DecidableEq ι] (p : ι → NominalParticle) (ε : ℝ)
    (cap : LogAllocation ι) (hε : 0 < ε) (hD : Separated p) : ∃! z, IsLogMax p ε cap z := by
  obtain ⟨z,hf,ho⟩ := log_global_maximizer p ε cap hε hD
  exact ⟨z, ⟨hf,ho⟩, fun y hy => log_maximizer_unique p ε cap y z hD hy ⟨hf,ho⟩⟩

theorem exists_unique_model_minimizer [DecidableEq ι] (p : ι → NominalParticle) (ε : ℝ)
    (cap scale : LogAllocation ι) (hε : 0 < ε) (hD : Separated p) (hs : ∀ k, 0 < scale k) :
    ∃! z, z ∈ LogFeasible p ε cap ∧
      ∀ y ∈ LogFeasible p ε cap, modelBudget scale z ≤ modelBudget scale y := by
  obtain ⟨z,hz,hu⟩ := exists_unique_log_maximizer p ε cap hε hD
  exact ⟨z,(continuous_optimum_iff p ε cap scale z hs).mp hz,
    fun y hy => hu y ((continuous_optimum_iff p ε cap scale y hs).mpr hy)⟩

theorem exists_unique_physical_maximizer [DecidableEq ι] (p : ι → NominalParticle)
    (ε : ℝ) (cap : LogAllocation ι) (hq : ∀ i, 0 < (p i).q)
    (hε : 0 < ε) (hD : Separated p) :
    ∃! z, ((∀ k, z k ≤ cap k) ∧ EventRobust Finset.univ (allocate p z) ε) ∧
      ∀ y, (∀ k, y k ≤ cap k) → EventRobust Finset.univ (allocate p y) ε →
        logObjective y ≤ logObjective z := by
  have physical (x : LogAllocation ι) := log_feasible_physical p ε cap x hq hD (by linarith)
  obtain ⟨z,hz,hu⟩ := exists_unique_log_maximizer p ε cap hε hD
  exact ⟨z,⟨(physical z).mp hz.1,fun y hc hy => hz.2 y ((physical y).mpr ⟨hc,hy⟩)⟩,
    fun y hy => hu y ⟨(physical y).mpr hy.1,fun x hx =>
      hy.2 x ((physical x).mp hx).1 ((physical x).mp hx).2⟩⟩

theorem exists_unique_model_bit_allocation [DecidableEq ι] (p : ι → NominalParticle) (ε : ℝ)
    (cap scale : LogAllocation ι) (hε : 0 < ε) (hD : Separated p) (hs : ∀ k, 0 < scale k) :
    ∃! b : LogAllocation ι, ∃ z ∈ LogFeasible p ε cap,
      (∀ k, b k = modelBit (scale k) (z k)) ∧
      ∀ y ∈ LogFeasible p ε cap, modelBudget scale z ≤ modelBudget scale y := by
  obtain ⟨z,hz,hu⟩ := exists_unique_model_minimizer p ε cap scale hε hD hs
  refine ⟨fun k => modelBit (scale k) (z k),⟨z,hz.1,fun _ => rfl,hz.2⟩,?_⟩
  rintro b ⟨y,hy,hb,hmin⟩
  have he := hu y ⟨hy,hmin⟩
  exact funext fun k => by rw [hb k,he]

end
end PhysCompress
