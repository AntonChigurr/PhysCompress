module

public import PhysCompress.OptimizationConstraints
public import Mathlib.Analysis.SpecialFunctions.Pow.Real

@[expose] public section

open Set Filter
open scoped Topology

namespace PhysCompress

noncomputable section

variable {ι : Type*}

theorem cap_pair_redundant (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι)
    (i j : ι) (hz : z ≤ cap) (hcap : NullCriterion (allocate p cap i) (allocate p cap j) ε) :
    NullCriterion (allocate p z i) (allocate p z j) ε :=
  allocated_criterion_mono p ε z cap hz i j hcap

theorem geometric_upper_bound (dx dy A B : ℝ) :
    (dx + A)^2 + (dy + B)^2 ≤ (Real.sqrt (dx^2+dy^2)+ Real.sqrt (A^2+B^2))^2 := by
  let d := Real.sqrt (dx^2+dy^2)
  let H := Real.sqrt (A^2+B^2)
  have hd : 0 ≤ d := Real.sqrt_nonneg _
  have hh : 0 ≤ H := Real.sqrt_nonneg _
  have hd2 : d^2 = dx^2+dy^2 := Real.sq_sqrt (by positivity)
  have hh2 : H^2 = A^2+B^2 := Real.sq_sqrt (by positivity)
  have hsq : (dx*A+dy*B)^2 ≤ (d*H)^2 := by
    rw [mul_pow,hd2,hh2]
    nlinarith only [sq_nonneg (dx*B-dy*A)]
  have hcross : dx*A+dy*B ≤ d*H := by
    by_contra! h
    have hp := mul_pos (sub_pos.mpr h) (add_pos_of_pos_of_nonneg
      ((mul_nonneg hd hh).trans_lt h) (mul_nonneg hd hh))
    nlinarith only [hsq,hp]
  change _ ≤ (d+H)^2
  nlinarith only [hd2,hh2,hcross]

theorem geometric_screen (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (i j : ι) (hD : 0 < separation p i j)
    (h : let R := Real.exp (cap (i,0)) + Real.exp (cap (j,0))
         let H := Real.sqrt ((Real.exp (cap (i,1))+Real.exp (cap (j,1)))^2 +
                            (Real.exp (cap (i,2))+Real.exp (cap (j,2)))^2)
         Real.exp R * (1 + H/Real.sqrt (separation p i j))^2 ≤ 1+ε) :
    NullCriterion (allocate p cap i) (allocate p cap j) ε := by
  let d := Real.sqrt (separation p i j)
  let H := Real.sqrt ((Real.exp (cap (i,1))+Real.exp (cap (j,1)))^2 +
                     (Real.exp (cap (i,2))+Real.exp (cap (j,2)))^2)
  let R := Real.exp (cap (i,0)) + Real.exp (cap (j,0))
  have hd : 0 < d := Real.sqrt_pos.mpr hD
  have hq : pairQ p i j cap ≤ (d+H)^2 := by
    unfold pairQ angularPolynomial
    convert geometric_upper_bound (|(p i).x-(p j).x|) (|(p i).y-(p j).y|)
      (Real.exp (cap (i,1))+Real.exp (cap (j,1))) (Real.exp (cap (i,2))+Real.exp (cap (j,2)))
      using 1 <;> first | rfl | ring
  have he : (d+H)^2 = (1+H/d)^2 * separation p i j := by
    rw [← Real.sq_sqrt hD.le]
    change (d+H)^2 = (1+H/d)^2 * d^2
    field_simp [hd.ne']
  unfold NullCriterion
  rw [← pairQ_eq_angularUpper,allocate_reference]
  change Real.exp R * pairQ p i j cap ≤ _
  calc
    _ ≤ Real.exp R * (d+H)^2 := mul_le_mul_of_nonneg_left hq (Real.exp_pos _).le
    _ ≤ _ := by rw [he,← mul_assoc]; exact mul_le_mul_of_nonneg_right h hD.le

theorem geometric_distance_threshold (R H d ε : ℝ) (hH : 0 ≤ H) (hd : 0 < d)
    (hε : 0 < 1+ε) (hR : R < Real.log (1+ε)) :
    Real.exp R * (1+H/d)^2 ≤ 1+ε ↔
      H / (Real.sqrt ((1+ε)/Real.exp R) - 1) ≤ d := by
  have he := Real.exp_pos R
  have hlt : Real.exp R < 1+ε := (Real.lt_log_iff_exp_lt hε).mp hR
  have hs : 1 < Real.sqrt ((1+ε)/Real.exp R) := by
    apply (Real.lt_sqrt (by norm_num)).mpr
    rw [one_pow, lt_div_iff₀ he, one_mul]
    exact hlt
  calc
    _ ↔ (1+H/d)^2 ≤ (1+ε)/Real.exp R := (le_div_iff₀' he).symm
    _ ↔ 1+H/d ≤ Real.sqrt ((1+ε)/Real.exp R) :=
      (Real.le_sqrt (by positivity) ((div_pos hε he).le)).symm
    _ ↔ H/d ≤ Real.sqrt ((1+ε)/Real.exp R)-1 := by
      constructor <;> intro h <;> linarith only [h]
    _ ↔ _ := by rw [div_le_iff₀ hd,div_le_iff₀ (sub_pos.mpr hs),mul_comm]

theorem screened_feasible_eq (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (keep : Set (PairIndex ι)) (hD : Separated p) (hε : 0 < 1+ε)
    (hs : ∀ ij : PairIndex ι, ij ∉ keep →
      NullCriterion (allocate p cap ij.val.1) (allocate p cap ij.val.2) ε) :
    {z : LogAllocation ι | z ≤ cap ∧ ∀ ij ∈ keep, pairF p ε ij.val.1 ij.val.2 z ≤ 0} =
      LogFeasible p ε cap := by
  classical
  ext z
  constructor
  · intro hz
    refine ⟨fun i j hij => ?_,hz.1⟩
    let k : PairIndex ι := ⟨(i,j),hij⟩
    by_cases hk : k ∈ keep
    · exact hz.2 k hk
    · exact (pairF_criterion p ε i j z hε (hD i j hij)).mpr
        (cap_pair_redundant p ε cap z i j hz.1 (hs k hk))
  · intro hz
    exact ⟨hz.2,fun ij _ => hz.1 _ _ ij.property⟩

end
end PhysCompress
