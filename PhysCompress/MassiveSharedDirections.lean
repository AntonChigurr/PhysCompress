module

public import PhysCompress.MassiveTreeExtrema

@[expose] public section

namespace PhysCompress.MassiveTree

noncomputable section

variable {V I : Type*} (P : MassiveTree V I)

theorem equal_angles (i j : I) (hx : P.x (P.vertex i) = P.x (P.vertex j))
    (hy : P.y (P.vertex i) = P.y (P.vertex j)) :
    P.cross i j = P.B i j + P.B j i := by
  simp [P.reference, D, dx, dy, hx, hy]

theorem zero_cross (i j : I) :
    P.cross i j = 0 ↔ P.μ i = 0 ∧ P.μ j = 0 ∧
      P.x (P.vertex i) = P.x (P.vertex j) ∧ P.y (P.vertex i) = P.y (P.vertex j) := by
  have hi := P.hq i
  have hj := P.hq j
  have a := P.hμ i
  have b := P.hμ j
  rw [P.reference]
  unfold D K dx dy B
  rw [add_eq_zero_iff_of_nonneg (by positivity) (by positivity),
      add_eq_zero_iff_of_nonneg (by positivity) (by positivity),
      mul_eq_zero, add_eq_zero_iff_of_nonneg (sq_nonneg _) (sq_nonneg _)]
  simp [hi.ne', hj.ne', div_eq_zero_iff, sub_eq_zero]
  tauto

theorem shared_positive (i j : I) (h : P.vertex i = P.vertex j)
    (hm : 0 < P.μ i ∨ 0 < P.μ j) :
    P.cross i j = P.B i j + P.B j i ∧ 0 < P.cross i j := by
  refine ⟨P.equal_angles i j (by rw [h]) (by rw [h]), (P.cross_nonneg i j).lt_of_ne ?_⟩
  intro hz
  obtain ⟨a,b,_⟩ := (P.zero_cross i j).mp hz.symm
  rcases hm with hi|hj <;> linarith

theorem shared_group [DecidableEq V] (s : Finset I) (v : V)
    (h : ∀ i ∈ s, P.vertex i = v) (e : TreeErrors V I) :
    ∀ i ∈ s, ∀ j ∈ s, P.changed e i j =
      P.μ i * (P.q j * Real.exp (e.energy j)) / (P.q i * Real.exp (e.energy i)) +
      P.μ j * (P.q i * Real.exp (e.energy i)) / (P.q j * Real.exp (e.energy j)) := by
  intro i hi j hj
  rw [changed, restored, restored, mu_cross (mul_pos (P.hq i) (Real.exp_pos _))
    (mul_pos (P.hq j) (Real.exp_pos _))]
  simp [h i hi, h j hj]

theorem shared_null [DecidableEq V] (i j : I) (h : P.vertex i = P.vertex j)
    (hi : P.μ i = 0) (hj : P.μ j = 0) (e : TreeErrors V I) :
    P.cross i j = 0 ∧ P.changed e i j = 0 := by
  refine ⟨(P.zero_cross i j).mpr ⟨hi,hj,by rw [h],by rw [h]⟩,?_⟩
  rw [changed, restored, restored, mu_cross (mul_pos (P.hq i) (Real.exp_pos _))
    (mul_pos (P.hq j) (Real.exp_pos _))]
  simp [h, hi, hj]

end
end PhysCompress.MassiveTree
