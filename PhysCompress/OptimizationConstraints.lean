module

public import PhysCompress.StrictConvexity

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

abbrev PairIndex (ι : Type*) := {ij : ι × ι // ij.1 ≠ ij.2}
abbrev OptConstraint (ι : Type*) := PairIndex ι ⊕ (ι × Fin 3)

variable {ι : Type*}

def constraintValue (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι) :
    OptConstraint ι → LogAllocation ι → ℝ
  | .inl ij => pairF p ε ij.val.1 ij.val.2
  | .inr k => fun z => z k - cap k

theorem pairF_comm (p : ι → NominalParticle) (ε : ℝ) (i j : ι) (z : LogAllocation ι) :
    pairF p ε i j z = pairF p ε j i z := by
  have ax : |(p i).x - (p j).x| = |(p j).x - (p i).x| := abs_sub_comm _ _
  have ay : |(p i).y - (p j).y| = |(p j).y - (p i).y| := abs_sub_comm _ _
  simp only [pairF, pairQ, angularPolynomial, separation]
  rw [ax, ay, add_comm (Real.exp (z (i,0))), add_right_comm _ (Real.exp (z (i,1))),
    add_right_comm _ (Real.exp (z (i,2)))]

theorem feasible_iff_constraints (p : ι → NominalParticle) (ε : ℝ)
    (cap z : LogAllocation ι) :
    z ∈ LogFeasible p ε cap ↔ ∀ c, constraintValue p ε cap c z ≤ 0 := by
  constructor
  · intro hz c
    rcases c with ij | k
    · exact hz.1 _ _ ij.property
    · exact sub_nonpos.mpr (hz.2 k)
  · intro h
    exact ⟨fun i j hij => h (.inl ⟨(i,j),hij⟩), fun k => sub_nonpos.mp (h (.inr k))⟩

theorem constraint_convex (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (c : OptConstraint ι) : ConvexOn ℝ univ (constraintValue p ε cap c) := by
  rcases c with ij | k
  · exact pairF_convex p ε ij.val.1 ij.val.2
  · refine ⟨convex_univ, ?_⟩
    intro x _ y _ a b _ _ h
    change a * x k + b * y k - cap k ≤ a * (x k - cap k) + b * (y k - cap k)
    linarith only [congrArg (fun t => t * cap k) h]

theorem constraint_continuous (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (c : OptConstraint ι) : Continuous (constraintValue p ε cap c) := by
  rcases c with ij | k
  · exact pairF_continuous p ε ij.val.1 ij.val.2
  · exact (continuous_apply k).sub continuous_const

def coordinateUnit [DecidableEq ι] (k : ι × Fin 3) : LogAllocation ι :=
  fun l => if l = k then 1 else 0

theorem constraint_strict_point [Fintype ι] (p : ι → NominalParticle) (ε : ℝ)
    (cap : LogAllocation ι) (hε : 0 < ε) (hD : Separated p) :
    ∃ z, ∀ c, constraintValue p ε cap c z < 0 := by
  obtain ⟨z, hp, hc⟩ := log_strict_feasible p ε cap hε hD
  refine ⟨z, fun c => ?_⟩
  rcases c with ij | k
  · exact hp _ _ ij.property
  · exact sub_neg.mpr (hc k)

end
end PhysCompress
