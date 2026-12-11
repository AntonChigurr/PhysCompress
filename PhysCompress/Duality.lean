module

public import PhysCompress.KKT
public import Mathlib.Data.EReal.Basic

@[expose] public section

open Set

namespace PhysCompress

noncomputable section

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

def dualValue (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) : EReal :=
  sSup (range fun z => (lagrangian p ε cap mult z : EReal))

theorem weak_duality (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι)
    (mult : OptConstraint ι → ℝ) (h : ∀ c, 0 ≤ mult c) (hz : z ∈ LogFeasible p ε cap) :
    (logObjective z : EReal) ≤ dualValue p ε cap mult :=
  (EReal.coe_le_coe_iff.mpr (lagrangian_dominates_feasible p ε cap z mult h hz)).trans
    (le_sSup (mem_range_self z))

theorem strong_duality (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι)
    (hε : 0 < ε) (hD : Separated p) :
    ∃ z mult, IsLogMax p ε cap z ∧ KKTCertificate p ε cap z mult ∧
      dualValue p ε cap mult = (logObjective z : EReal) ∧
      ∀ other, (∀ c, 0 ≤ other c) → dualValue p ε cap mult ≤ dualValue p ε cap other := by
  obtain ⟨z,hz,_⟩ := exists_unique_log_maximizer p ε cap hε hD
  obtain ⟨mult,hm⟩ := kkt_necessary p ε cap z hε hD hz
  have hd := weak_duality p ε cap z mult hm.dual hz.1
  have hu : dualValue p ε cap mult ≤ (logObjective z : EReal) := by
    apply sSup_le
    rintro _ ⟨x,rfl⟩
    exact EReal.coe_le_coe_iff.mpr ((kkt_lagrangian_max p ε cap z mult hm).2 x)
  exact ⟨z,mult,hz,hm,le_antisymm hu hd,fun other h => hu.trans (weak_duality p ε cap z other h hz.1)⟩

end
end PhysCompress
