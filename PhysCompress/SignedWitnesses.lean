module
public import PhysCompress.SignedGeometry

@[expose] public section
namespace PhysCompress.Signed
noncomputable section

def rest : FourMomentum := ⟨1,0,0,0⟩
def moved : FourMomentum := ⟨1000001/999999,2000/999999,0,0⟩
def escape (z : ℝ) : FourMomentum := ⟨1,2,z,0⟩
def two (p r : FourMomentum) : Bool → FourMomentum := fun i => if i then r else p
def mass (p r : FourMomentum) := invariantMassSq {false,true} (two p r)

theorem two_mass (p r : FourMomentum) :
    mass p r = minkowski p p + minkowski r r + 2*minkowski p r := by
  simpa [mass, two] using invariantMassSq_pair (two p r) false true (by decide)

theorem witness (z : ℝ) :
    minkowski rest rest = 1 ∧ minkowski moved moved = 1 ∧
    minkowski (escape z) (escape z) = -3-z^2 ∧
    2*minkowski rest (escape z) = 2 ∧
    |2*minkowski moved (escape z) - 2*minkowski rest (escape z)| ≤
      (1/100)*|2*minkowski rest (escape z)| ∧
    mass rest (escape z) = -z^2 ∧
    mass moved (escape z) - mass rest (escape z) = -(7996/999999) := by
  norm_num [two_mass, rest, moved, escape, minkowski, abs_of_neg]
  ring_nf
  norm_num

theorem cancellation :
    mass rest (escape 0) = 0 ∧ mass moved (escape 0) ≠ 0 := by
  norm_num [two_mass, rest, moved, escape, minkowski]

theorem amplification (K δ : ℝ) (hk : 0 < K) (hd : 0 < δ) :
    ∃ z : ℝ, 0 < |mass rest (escape z)| ∧ |mass rest (escape z)| < δ ∧
      K * |mass rest (escape z)| < |mass moved (escape z) - mass rest (escape z)| := by
  let x := min (δ/2) ((7996/999999)/(2*K))
  have hx : 0 < x := by unfold x; positivity
  have h₁ : x ≤ δ/2 := min_le_left _ _
  have h₂ : x ≤ (7996/999999)/(2*K) := min_le_right _ _
  have h₃ := (le_div_iff₀ (by positivity : 0 < 2*K)).mp h₂
  let z := Real.sqrt x
  obtain ⟨_,_,_,_,_,ha,hb⟩ := witness z
  refine ⟨z, ?_⟩
  rw [hb, ha, abs_neg, show z^2 = x from Real.sq_sqrt hx.le, abs_of_pos hx, abs_neg,
    abs_of_pos (by norm_num : (0:ℝ)<7996/999999)]
  exact ⟨hx, by linarith, by linarith⟩

theorem nontrivialMixed :
    minkowski (escape 1) (escape 1) < 0 ∧
    0 < |mass moved (escape 1) - mass rest (escape 1)| ∧
    |mass moved (escape 1) - mass rest (escape 1)| ≤ (1/100)*|mass rest (escape 1)| := by
  obtain ⟨_,_,hm,_,_,ha,hb⟩ := witness 1
  rw [hm,hb,ha]
  norm_num

end
end PhysCompress.Signed
