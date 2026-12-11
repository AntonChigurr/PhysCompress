module

public import PhysCompress.ConstraintScreening

@[expose] public section

open Set Filter
open scoped Topology

namespace PhysCompress

noncomputable section

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

def selectedRadius (i j : ι) (L : ℝ) (k : ι) : ℝ :=
  if k = i ∨ k = j then 3 * L / 4 else L / 10

omit [Fintype ι] in
theorem selected_radius_margins (i j x y : ι) (L : ℝ) (hL : 0 < L) (hxy : x ≠ y)
    (hother : ¬ ((x=i ∧ y=j) ∨ (x=j ∧ y=i))) :
    selectedRadius i j L x + selectedRadius i j L y < L := by
  by_cases hx : x=i ∨ x=j <;> by_cases hy : y=i ∨ y=j
  · exfalso
    rcases hx with rfl | rfl <;> rcases hy with rfl | rfl
    · exact hxy rfl
    · exact hother (Or.inl ⟨rfl,rfl⟩)
    · exact hother (Or.inr ⟨rfl,rfl⟩)
    · exact hxy rfl
  all_goals simp only [selectedRadius,hx,hy,ite_true,ite_false]; linarith

theorem worst_case_pair_irredundancy (p : ι → NominalParticle) (ε : ℝ) (i j : ι)
    (hij : i ≠ j) (hε : 0 < ε) (hD : Separated p) :
    ∃ cap z : LogAllocation ι, (∀ k, z k < cap k) ∧
      ¬ NullCriterion (allocate p z i) (allocate p z j) ε ∧
      ¬ NullCriterion (allocate p z j) (allocate p z i) ε ∧
      ∀ x y, x ≠ y → ¬ ((x=i ∧ y=j) ∨ (x=j ∧ y=i)) →
        NullCriterion (allocate p z x) (allocate p z y) ε := by
  let L := Real.log (1+ε)
  have hL : 0 < L := Real.log_pos (by linarith)
  have heL : Real.exp L = 1+ε := Real.exp_log (by linarith)
  let r := selectedRadius i j L
  have hr (k) : 0 < r k := by
    unfold r selectedRadius
    split <;> linarith
  let F := fun (x y : ι) (a : ℝ) => Real.exp (r x+r y) *
    ((|(p x).x-(p y).x|+a+a)^2+(|(p x).y-(p y).y|+a+a)^2)
  have hc (x y) : Continuous (F x y) := by dsimp [F]; fun_prop
  have hzero (x y) : F x y 0 = Real.exp (r x+r y) * separation p x y := by
    simp [F,separation]
  have upper (x y) (hxy : x ≠ y) (hother : ¬ ((x=i∧y=j)∨(x=j∧y=i))) :
      ∀ᶠ a in 𝓝 (0 : ℝ), F x y a < (1+ε)*separation p x y := by
    have h := Real.exp_lt_exp.mpr (selected_radius_margins i j x y L hL hxy hother)
    rw [heL] at h
    exact (hc x y).continuousAt (Iio_mem_nhds (by
      rw [hzero]
      exact mul_lt_mul_of_pos_right h (hD x y hxy)))
  have lower (x y) (hxy : x ≠ y) (hx : x=i∨x=j) (hy : y=i∨y=j) :
      ∀ᶠ a in 𝓝 (0 : ℝ), (1+ε)*separation p x y < F x y a := by
    have h : L < r x+r y := by simp [r,selectedRadius,hx,hy]; linarith
    have hh := Real.exp_lt_exp.mpr h
    rw [heL] at hh
    exact (hc x y).continuousAt (Ioi_mem_nhds (by
      rw [hzero]
      exact mul_lt_mul_of_pos_right hh (hD x y hxy)))
  have hall : ∀ᶠ a in 𝓝 (0 : ℝ), ∀ x y, x ≠ y → ¬ ((x=i∧y=j)∨(x=j∧y=i)) →
      F x y a < (1+ε)*separation p x y := by
    rw [Filter.eventually_all]
    intro x
    rw [Filter.eventually_all]
    intro y
    by_cases hxy : x = y
    · exact Eventually.of_forall fun _ hn _ => (hn hxy).elim
    · by_cases hh : (x=i∧y=j)∨(x=j∧y=i)
      · exact Eventually.of_forall fun _ _ hn => (hn hh).elim
      · exact (upper x y hxy hh).mono fun _ h _ _ => h
  obtain ⟨δ,hδ,hball⟩ := Metric.eventually_nhds_iff.mp
    ((hall.and (lower i j hij (Or.inl rfl) (Or.inr rfl))).and
      (lower j i hij.symm (Or.inr rfl) (Or.inl rfl)))
  let a := δ/2
  have ha : 0 < a := by dsimp [a]; positivity
  obtain ⟨⟨hgood,hbad⟩,hbad'⟩ := hball (show dist a (0:ℝ) < δ by
    rw [Real.dist_eq,sub_zero,abs_of_pos ha]
    dsimp [a]; linarith)
  let z : LogAllocation ι := fun k => if k.2=0 then Real.log (r k.1) else Real.log a
  have eval (x y) : NullCriterion (allocate p z x) (allocate p z y) ε ↔
      F x y a ≤ (1+ε)*separation p x y := by
    unfold NullCriterion
    rw [allocate_reference,← pairQ_eq_angularUpper]
    change Real.exp (Real.exp (z (x,0))+Real.exp (z (y,0))) * pairQ p x y z ≤ _ ↔ _
    simp [F,pairQ,angularPolynomial,z,Real.exp_log (hr _),Real.exp_log ha]
  exact ⟨fun k => z k+1,z,fun _ => lt_add_one _,fun h => (not_le_of_gt hbad) ((eval i j).mp h),
    fun h => (not_le_of_gt hbad') ((eval j i).mp h),fun x y hxy hh => (eval x y).mpr ((hgood x y hxy hh).le)⟩

end
end PhysCompress
