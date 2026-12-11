module

public import PhysCompress.Gradients
public import PhysCompress.MultiplierSeparation

@[expose] public section

open Set
open scoped BigOperators Topology

namespace PhysCompress

noncomputable section

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

def lagrangian (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) (z : LogAllocation ι) : ℝ :=
  logObjective z - ∑ c, mult c * constraintValue p ε cap c z

theorem lagrangian_split (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) (z : LogAllocation ι) :
    lagrangian p ε cap mult z = logObjective z -
      (∑ i : PairIndex ι, mult (.inl i) * pairF p ε i.val.1 i.val.2 z) -
      (∑ k : ι × Fin 3, mult (.inr k) * (z k - cap k)) := by
  rw [lagrangian, Fintype.sum_sum_type]
  simp only [constraintValue]
  ring

def lagrangianGradient (p : ι → NominalParticle) (mult : OptConstraint ι → ℝ)
    (z : LogAllocation ι) : LogAllocation ι :=
  (fun _ => 1) - ∑ c, mult c • constraintGradient p z c

structure KKTCertificate (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) : Prop where
  primal : z ∈ LogFeasible p ε cap
  dual : ∀ c, 0 ≤ mult c
  stationary : lagrangianGradient p mult z = 0
  complementary : ∀ c, mult c * constraintValue p ε cap c z = 0

theorem lagrangian_directional_derivative (p : ι → NominalParticle) (ε : ℝ)
    (cap z d : LogAllocation ι) (mult : OptConstraint ι → ℝ) :
    HasDerivAt (fun t => lagrangian p ε cap mult (allocationLine z d t))
      (allocationDot (lagrangianGradient p mult z) d) 0 := by
  have ho : HasDerivAt (fun t => logObjective (allocationLine z d t)) (logObjective d) 0 := by
    have he (t : ℝ) : logObjective (allocationLine z d t) = logObjective z + t * logObjective d := by
      simpa [allocationLine] using logObjective_blend z d 1 t
    simp_rw [he]
    simpa using (((hasDerivAt_id (0 : ℝ)).mul_const (logObjective d)).const_add (logObjective z))
  have hc := HasDerivAt.fun_sum (u := Finset.univ) (fun c _ =>
    (constraint_directional_derivative p ε cap z d c).const_mul (mult c))
  have hd : allocationDot (lagrangianGradient p mult z) d =
      logObjective d - ∑ c, mult c * allocationDot (constraintGradient p z c) d := by
    rw [lagrangianGradient,dot_sub_left,dot_sum_left]
    simp only [dot_smul_left,
      show allocationDot (fun _ => 1) d = logObjective d by simp [allocationDot,logObjective]]
  rw [hd]
  exact ho.sub hc

theorem lagrangian_supporting (p : ι → NominalParticle) (ε : ℝ)
    (cap x y : LogAllocation ι) (mult : OptConstraint ι → ℝ) (hmult : ∀ c, 0 ≤ mult c) :
    lagrangian p ε cap mult y ≤
      lagrangian p ε cap mult x + allocationDot (lagrangianGradient p mult x) (y-x) := by
  have hc := Finset.sum_le_sum (s := Finset.univ) (fun c _ =>
    mul_le_mul_of_nonneg_left (constraint_supporting p ε cap x y c) (hmult c))
  simp only [mul_add, Finset.sum_add_distrib] at hc
  have he : allocationDot (fun _ => 1) (y-x) = logObjective y - logObjective x := by
    simp [allocationDot,logObjective,Finset.sum_sub_distrib]
  simp only [lagrangian,lagrangianGradient,dot_sub_left,dot_sum_left,dot_smul_left,he]
  linarith only [hc]

theorem lagrangian_dominates_feasible (p : ι → NominalParticle) (ε : ℝ)
    (cap z : LogAllocation ι) (mult : OptConstraint ι → ℝ) (hmult : ∀ c, 0 ≤ mult c)
    (hz : z ∈ LogFeasible p ε cap) : logObjective z ≤ lagrangian p ε cap mult z := by
  have hc := (feasible_iff_constraints p ε cap z).mp hz
  have h := Finset.sum_nonpos (s := Finset.univ) (fun c _ => mul_nonpos_of_nonneg_of_nonpos (hmult c) (hc c))
  unfold lagrangian
  linarith only [h]

theorem kkt_lagrangian_max (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) (h : KKTCertificate p ε cap z mult) :
    lagrangian p ε cap mult z = logObjective z ∧ ∀ x, lagrangian p ε cap mult x ≤ logObjective z := by
  have he : lagrangian p ε cap mult z = logObjective z := by simp [lagrangian,h.complementary]
  refine ⟨he,fun x => ?_⟩
  simpa [h.stationary, allocationDot, he] using lagrangian_supporting p ε cap z x mult h.dual

theorem kkt_sufficient (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) (h : KKTCertificate p ε cap z mult) : IsLogMax p ε cap z :=
  ⟨h.primal,fun x hx => (lagrangian_dominates_feasible p ε cap x mult h.dual hx).trans
    ((kkt_lagrangian_max p ε cap z mult h).2 x)⟩

theorem kkt_necessary (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι)
    (hε : 0 < ε) (hD : Separated p) (hz : IsLogMax p ε cap z) :
    ∃ mult, KKTCertificate p ε cap z mult := by
  obtain ⟨mult,hmult,hmax⟩ := slater_multipliers p ε cap z hz (constraint_strict_point p ε cap hε hD)
  have he : lagrangian p ε cap mult z = logObjective z :=
    le_antisymm (hmax z) (lagrangian_dominates_feasible p ε cap z mult hmult hz.1)
  have hs : (∑ c, mult c * constraintValue p ε cap c z) = 0 := by
    unfold lagrangian at he
    linarith only [he]
  have hnon (c : OptConstraint ι) : mult c * constraintValue p ε cap c z ≤ 0 :=
    mul_nonpos_of_nonneg_of_nonpos (hmult c) ((feasible_iff_constraints p ε cap z).mp hz.1 c)
  refine ⟨mult, hz.1,hmult,?_,fun c => ?_⟩
  · funext k
    have h0 : allocationLine z (coordinateUnit k) 0 = z := by simp [allocationLine]
    have hm : IsLocalMax (fun t => lagrangian p ε cap mult (allocationLine z (coordinateUnit k) t)) 0 := by
      refine Filter.Eventually.of_forall fun t => ?_
      change lagrangian p ε cap mult (allocationLine z (coordinateUnit k) t) ≤
        lagrangian p ε cap mult (allocationLine z (coordinateUnit k) 0)
      rw [h0,he]
      exact hmax _
    have hd := hm.hasDerivAt_eq_zero (lagrangian_directional_derivative p ε cap z (coordinateUnit k) mult)
    simpa only [dot_unit_right, Pi.zero_apply] using hd
  · have hl := Finset.sum_nonpos (s := Finset.univ.erase c) (fun j _ => hnon j)
    have hsum := Finset.sum_erase_add Finset.univ (fun j => mult j * constraintValue p ε cap j z)
      (Finset.mem_univ c)
    exact le_antisymm (hnon c) (by linarith only [hl,hsum,hs])

end
end PhysCompress
