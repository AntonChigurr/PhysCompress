module

public import PhysCompress.ConicCaratheodory
public import PhysCompress.KKT

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

def supportedFeasible (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) : Set (LogAllocation ι) :=
  {z | ∀ c, 0 < mult c → constraintValue p ε cap c z ≤ 0}

theorem supported_objective_bound (p : ι → NominalParticle) (ε : ℝ) (cap z y : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) (h : KKTCertificate p ε cap z mult)
    (hy : y ∈ supportedFeasible p ε cap mult) : logObjective y ≤ logObjective z := by
  have hn : ∀ c, mult c * constraintValue p ε cap c y ≤ 0 := by
    intro c
    rcases (h.dual c).lt_or_eq with hp | hz
    · exact mul_nonpos_of_nonneg_of_nonpos hp.le (hy c hp)
    · simp [← hz]
  have hh := Finset.sum_nonpos (s := Finset.univ) fun c _ => hn c
  have hm := (kkt_lagrangian_max p ε cap z mult h).2 y
  unfold lagrangian at hm
  linarith only [hh,hm]

theorem supported_optimum_unique (p : ι → NominalParticle) (ε : ℝ) (cap z y : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) (hD : Separated p) (h : KKTCertificate p ε cap z mult)
    (hy : y ∈ supportedFeasible p ε cap mult) (he : logObjective y = logObjective z) : y = z := by
  by_contra hn
  obtain ⟨k,hk⟩ : ∃ k, y k ≠ z k := by
    by_contra! hh
    exact hn (funext hh)
  have hcoverage : ∃ c, 0 < mult c ∧ constraintGradient p z c k ≠ 0 := by
    by_contra! hh
    have hz : (∑ c, mult c • constraintGradient p z c) k = 1 := by
      have hs := congrFun h.stationary k
      change 1 - (∑ c, mult c • constraintGradient p z c) k = 0 at hs
      linarith only [hs]
    have hs : (∑ c, mult c • constraintGradient p z c) k = 0 := by
      rw [Finset.sum_apply]
      apply Finset.sum_eq_zero
      intro c _
      change mult c * constraintGradient p z c k = 0
      rcases (h.dual c).lt_or_eq with hp | hzero
      · rw [hh c hp,mul_zero]
      · rw [← hzero,zero_mul]
    linarith only [hz,hs]
  obtain ⟨c,hc,hg⟩ := hcoverage
  let m : LogAllocation ι := (1/2:ℝ) • y+(1/2:ℝ) • z
  have hz := (feasible_iff_constraints p ε cap z).mp h.primal
  have hn (l : OptConstraint ι) (hp : 0 < mult l) : constraintValue p ε cap l m ≤ 0 :=
    ((constraint_convex p ε cap l).2 (mem_univ y) (mem_univ z)
      (by norm_num) (by norm_num) (by norm_num)).trans
      (add_nonpos (mul_nonpos_of_nonneg_of_nonpos (by norm_num) (hy l hp))
        (mul_nonpos_of_nonneg_of_nonpos (by norm_num) (hz l)))
  have hstrict : constraintValue p ε cap c m < 0 := by
    rcases c with ij | l
    · have hi : k.1 = ij.val.1 ∨ k.1 = ij.val.2 := by
        by_contra! hp
        exact hg (pair_gradient_unrelated p _ _ z k hp.1 hp.2)
      have hd : ¬ PairAgrees y z ij.val.1 ij.val.2 := by
        intro hh
        rcases hi with hi | hi
        · exact hk ((congrArg (fun i => y (i,k.2)) hi).trans
            ((hh k.2).1.trans (congrArg (fun i => z (i,k.2)) hi).symm))
        · exact hk ((congrArg (fun i => y (i,k.2)) hi).trans
            ((hh k.2).2.trans (congrArg (fun i => z (i,k.2)) hi).symm))
      exact (pairF_directional_strict p ε _ _ (hD _ _ ij.property) y z _ _
        (by norm_num) (by norm_num) (by norm_num) hd).trans_le
        (add_nonpos (mul_nonpos_of_nonneg_of_nonpos (by norm_num) (hy (.inl ij) hc))
          (mul_nonpos_of_nonneg_of_nonpos (by norm_num) (hz (.inl ij))))
    · have hl : k = l := by
        by_contra hh
        exact hg (by simp [constraintGradient,coordinateUnit,hh])
      subst l
      have h₁ := hy (.inr k) hc
      have h₂ := hz (.inr k)
      change y k - cap k ≤ 0 at h₁
      change z k - cap k ≤ 0 at h₂
      change (1/2 : ℝ)*y k+(1/2 : ℝ)*z k-cap k < 0
      rcases lt_or_gt_of_ne hk with hh | hh <;> linarith only [h₁,h₂,hh]
  have hsum : (∑ l, mult l * constraintValue p ε cap l m) < 0 := by
    apply Finset.sum_neg'
    · intro l _
      rcases (h.dual l).lt_or_eq with hp | hh
      · exact mul_nonpos_of_nonneg_of_nonpos hp.le (hn l hp)
      · simp [← hh]
    · exact ⟨c,Finset.mem_univ _,mul_neg_of_pos_of_neg hc hstrict⟩
  have ho : logObjective m = logObjective z := by
    dsimp [m]
    rw [logObjective_blend,he]
    ring
  have hm := (kkt_lagrangian_max p ε cap z mult h).2 m
  unfold lagrangian at hm
  linarith only [ho,hsum,hm]

theorem sparse_kkt_certificate (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι)
    (hε : 0 < ε) (hD : Separated p) (hz : IsLogMax p ε cap z) :
    ∃ mult, KKTCertificate p ε cap z mult ∧
      (Finset.univ.filter fun c => 0 < mult c).card ≤ 3 * Fintype.card ι ∧
      (∀ c, 0 < mult c → constraintValue p ε cap c z = 0) ∧
      z ∈ supportedFeasible p ε cap mult ∧
      (∀ y ∈ supportedFeasible p ε cap mult, logObjective y ≤ logObjective z) ∧
      ∀ y ∈ supportedFeasible p ε cap mult, logObjective y = logObjective z → y = z := by
  obtain ⟨w,hw⟩ := kkt_necessary p ε cap z hε hD hz
  obtain ⟨a,ha,haz,he,hcnt⟩ := conic_caratheodory_finite (constraintGradient p z) w hw.dual
  have hcert : KKTCertificate p ε cap z a := by
    refine ⟨hz.1,ha,?_ ,fun c => ?_⟩
    · unfold lagrangianGradient at *
      rw [he]
      exact hw.stationary
    · by_cases h0 : w c = 0
      · rw [haz c h0,zero_mul]
      · rw [(mul_eq_zero.mp (hw.complementary c)).resolve_left h0,mul_zero]
  have hd : Module.finrank ℝ (LogAllocation ι) = 3 * Fintype.card ι := by
    rw [Module.finrank_pi_fintype]
    simp [Fintype.card_prod,Nat.mul_comm]
  exact ⟨a,hcert,hcnt.trans_eq hd,fun c hp =>
    (mul_eq_zero.mp (hcert.complementary c)).resolve_left hp.ne',
    fun c _ => (feasible_iff_constraints p ε cap z).mp hz.1 c,
    fun y hy => supported_objective_bound p ε cap z y a hcert hy,
    fun y hy he => supported_optimum_unique p ε cap z y a hD hcert hy he⟩

end
end PhysCompress
