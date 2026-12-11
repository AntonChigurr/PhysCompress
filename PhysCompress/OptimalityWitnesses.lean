module

public import PhysCompress.Duality
public import PhysCompress.OptimalityGap
public import PhysCompress.SparseCertificate
public import PhysCompress.Irredundancy
public import PhysCompress.ConvexityWitnesses

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress.OptimalityWitnesses

noncomputable section

open PhysCompress.ConvexityWitnesses

def pairEvent : Fin 2 → NominalParticle := ![⟨1,0,0⟩,⟨1,1,0⟩]

def firstPair : PairIndex (Fin 2) := ⟨(0,1),by decide⟩

def activeQ : ℝ := 125501 / 125000

def activeRadius : ℝ := Real.log ((21/20)/activeQ)/2

def activeLogs : LogAllocation (Fin 2) := fun k =>
  if k.2 = 0 then Real.log activeRadius else Real.log (1/1000)

def activeCaps : LogAllocation (Fin 2) := fun k =>
  if k.2 = 0 then activeLogs k + 1 else activeLogs k

def activeMultipliers : OptConstraint (Fin 2) → ℝ
  | .inl ij => if ij = firstPair then 1 / activeRadius else 0
  | .inr k => 1 - pairGradient pairEvent 0 1 activeLogs k / activeRadius

theorem active_radius_lower : (1/100 : ℝ) < activeRadius := by
  have hpos : 0 < (21/20 : ℝ)/activeQ := by norm_num [activeQ]
  have h := Real.add_one_le_exp (-Real.log ((21/20)/activeQ))
  rw [Real.exp_neg,Real.exp_log hpos] at h
  unfold activeRadius
  norm_num [activeQ] at h ⊢
  linarith only [h]

theorem active_radius_pos : 0 < activeRadius := (by norm_num : (0:ℝ) < 1/100).trans active_radius_lower

theorem active_pair_log_zero : pairF pairEvent (1/20) 0 1 activeLogs = 0 := by
  have er : Real.exp (Real.log activeRadius) = activeRadius := Real.exp_log active_radius_pos
  have ea : Real.exp (Real.log (1/1000 : ℝ)) = 1/1000 := Real.exp_log (by norm_num)
  have hq : pairQ pairEvent 0 1 activeLogs = activeQ := by
    norm_num [pairQ,angularPolynomial,pairEvent,activeLogs,activeQ,ea]
  have hd : separation pairEvent 0 1 = 1 := by norm_num [pairEvent,separation]
  have hlog := Real.log_div (show (21/20 : ℝ) ≠ 0 by norm_num)
    (show activeQ ≠ 0 by norm_num [activeQ])
  rw [pairF,hq,hd]
  change Real.exp (Real.log activeRadius) + Real.exp (Real.log activeRadius) + Real.log activeQ -
    Real.log ((1+1/20)*1) = 0
  rw [er]
  norm_num [activeRadius]
  linarith only [hlog]

theorem active_pair_physical :
    NullRobust (allocate pairEvent activeLogs 0) (allocate pairEvent activeLogs 1) (1/20) ∧
    pairF pairEvent (1/20) 0 1 activeLogs = 0 ∧ ∀ k, 0 < Real.exp (activeLogs k) := by
  exact ⟨(pairF_robust pairEvent _ 0 1 activeLogs (by norm_num)
    (by norm_num [separation,pairEvent]) (by norm_num [pairEvent]) (by norm_num [pairEvent])).mp
      active_pair_log_zero.le,active_pair_log_zero,fun _ => Real.exp_pos _⟩

theorem active_gradient_values (k : Fin 2 × Fin 3) :
    (k.2 = 0 → pairGradient pairEvent 0 1 activeLogs k = activeRadius) ∧
    pairGradient pairEvent 0 1 activeLogs k ≤ activeRadius := by
  obtain ⟨i,k⟩ := k
  have er : Real.exp (Real.log activeRadius) = activeRadius := Real.exp_log active_radius_pos
  have ea : Real.exp (Real.log (1/1000 : ℝ)) = 1/1000 := Real.exp_log (by norm_num)
  have hh := active_radius_lower
  fin_cases i <;> fin_cases k <;>
    norm_num [pairGradient,coordinateUnit,activeLogs,pairQ,angularPolynomial,pairX,pairY,pairEvent,er,ea] <;>
    linarith only [hh]

theorem positive_pair_kkt :
    KKTCertificate pairEvent (1/20) activeCaps activeLogs activeMultipliers ∧
      0 < activeMultipliers (.inl firstPair) := by
  have hf : activeLogs ∈ LogFeasible pairEvent (1/20) activeCaps := by
    refine ⟨fun i j hij => ?_,fun k => ?_⟩
    · fin_cases i <;> fin_cases j
      · exact (hij rfl).elim
      · exact active_pair_log_zero.le
      · rw [pairF_comm]; exact active_pair_log_zero.le
      · exact (hij rfl).elim
    · unfold activeCaps
      split <;> linarith
  refine ⟨⟨hf,?_,?_,?_⟩,?_⟩
  · intro c
    rcases c with ij | k
    · change 0 ≤ if ij = firstPair then 1 / activeRadius else (0 : ℝ)
      split
      · exact div_nonneg (by norm_num) active_radius_pos.le
      · exact le_rfl
    · exact sub_nonneg.mpr ((div_le_iff₀ active_radius_pos).mpr
        (by simpa using (active_gradient_values k).2))
  · have hpair :
        (∑ ij : PairIndex (Fin 2), activeMultipliers (.inl ij) •
          constraintGradient pairEvent activeLogs (.inl ij)) =
          (1/activeRadius) • pairGradient pairEvent 0 1 activeLogs := by
      rw [Finset.sum_eq_single firstPair]
      · simp [activeMultipliers,constraintGradient,firstPair]
      · intro ij _ hj
        simp [activeMultipliers,hj]
      · simp
    have hcap :
        (∑ l : Fin 2 × Fin 3, activeMultipliers (.inr l) •
          constraintGradient pairEvent activeLogs (.inr l)) =
          fun k => activeMultipliers (.inr k) := by
      funext k
      simp [Finset.sum_apply,constraintGradient,coordinateUnit,mul_ite]
    unfold lagrangianGradient
    rw [Fintype.sum_sum_type,hpair,hcap]
    funext k
    change 1 - ((1 / activeRadius) * pairGradient pairEvent 0 1 activeLogs k +
      (1 - pairGradient pairEvent 0 1 activeLogs k / activeRadius)) = 0
    ring
  · intro c
    rcases c with ij | k
    · by_cases h : ij = firstPair
      · subst ij
        change _ * pairF pairEvent (1/20) 0 1 activeLogs = 0
        rw [active_pair_log_zero,mul_zero]
      · simp [activeMultipliers,h]
    · by_cases h : k.2 = 0
      · simp [activeMultipliers,(active_gradient_values k).1 h,active_radius_pos.ne']
      · simp [constraintValue,activeCaps,h]
  · change 0 < if firstPair = firstPair then 1/activeRadius else 0
    simp [active_radius_pos]

theorem active_physical_optimizer : IsLogMax pairEvent (1/20) activeCaps activeLogs :=
  kkt_sufficient _ _ _ _ _ positive_pair_kkt.1

theorem cap_optimizer : IsLogMax event (1/20) small small := by
  refine ⟨⟨small_feasible.1,fun _ => le_rfl⟩,?_⟩
  intro x hx
  exact Finset.sum_le_sum fun k _ => hx.2 k

theorem optimal_zero_gap :
    gapUpper event (1/20) small small (fun _ => 0) - logObjective small = 0 := by
  have hl (k : Fin 3 × Fin 3) : optimizerLower small small k = small k := by
    have h := Finset.sum_erase_add Finset.univ small (Finset.mem_univ k)
    unfold optimizerLower logObjective
    linarith only [h]
  simp [gapUpper,hl,lagrangian,pairOnly]

theorem nonoptimal_positive_gap :
    ∃ opt, IsLogMax event (1/20) large opt ∧
      smaller ∈ LogFeasible event (1/20) large ∧ logObjective smaller < logObjective opt ∧
      0 < gapUpper event (1/20) large smaller (fun _ => 0) - logObjective smaller := by
  obtain ⟨opt,ho,_⟩ := exists_unique_log_maximizer event (1/20) large (by norm_num) witness_separated
  have hs := distinct_feasible_midpoint.2.1
  have hlt : logObjective smaller < logObjective small :=
    Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty
      (fun _ _ => Real.log_lt_log (by norm_num) (by norm_num))
  have h := hlt.trans_le (ho.2 small small_feasible)
  exact ⟨opt,ho,hs,h,(sub_pos.mpr h).trans_le
    (certified_objective_gap event _ large smaller opt (fun _ => 0) (fun _ => le_rfl) hs ho).2⟩

theorem distant_pair_screened :
    ∀ z : LogAllocation (Fin 3), z ≤ small →
      NullCriterion (allocate event z 0) (allocate event z 1) (1/20) := by
  intro z hz
  apply cap_pair_redundant event _ small z 0 1 hz
  apply geometric_screen event (1/20) small 0 1 (witness_separated _ _ (by decide))
  have he : Real.exp (Real.log (1/1000 : ℝ)) = 1/1000 := Real.exp_log (by norm_num)
  have hd : separation event 0 1 = 1 := by norm_num [separation,event]
  dsimp only [small]
  rw [he,hd,Real.sqrt_one,div_one]
  have hH : Real.sqrt ((1/1000+1/1000 : ℝ)^2+(1/1000+1/1000)^2) ≤ 1/250 :=
    Real.sqrt_le_iff.mpr (by norm_num)
  have hsq := pow_le_pow_left₀
    (show 0 ≤ 1+Real.sqrt ((1/1000+1/1000 : ℝ)^2+(1/1000+1/1000)^2) by positivity)
    (add_le_add_right hH 1) (2 : ℕ)
  exact (mul_le_mul small_energy_exponential hsq (by positivity) (by norm_num)).trans (by norm_num)

theorem irredundant_pair_witness :
    ∃ cap z : LogAllocation (Fin 3), z ≤ cap ∧
      ¬ NullCriterion (allocate event z 0) (allocate event z 1) (1/20) ∧
      NullCriterion (allocate event z 0) (allocate event z 2) (1/20) ∧
      NullCriterion (allocate event z 1) (allocate event z 2) (1/20) := by
  obtain ⟨cap,z,hcap,hbad,_,hgood⟩ := worst_case_pair_irredundancy event (1/20) 0 1
    (by decide) (by norm_num) witness_separated
  exact ⟨cap,z,fun k => (hcap k).le,hbad,hgood 0 2 (by decide) (by decide),
    hgood 1 2 (by decide) (by decide)⟩

theorem certified_rounding_witness :
    ∃ b, integerLogs scale b ∈ LogFeasible event (1/20) small ∧
      (∀ a, integerLogs scale a ∈ LogFeasible event (1/20) small → integerCost b ≤ integerCost a) ∧
      (integerCost (roundedBits scale small) : ℝ) - integerCost b < 9 := by
  obtain ⟨b,hb,hm,_,hg⟩ := certified_rounding_gap event (1/20) small scale small small
    (fun _ => 0) (fun _ => le_rfl) (by norm_num) witness_separated witness_scale_pos witness_scale_cap
    cap_optimizer.1 cap_optimizer
  rw [optimal_zero_gap] at hg
  exact ⟨b,hb,hm,by norm_num at hg ⊢; exact hg⟩

end
end PhysCompress.OptimalityWitnesses
