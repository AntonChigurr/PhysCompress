module

public import PhysCompress.MassiveTreeCertificate
public import PhysCompress.CorrelatedConvexity

@[expose] public section

namespace PhysCompress.MassiveTree

noncomputable section

variable {V I : Type*} [Fintype V] [DecidableEq V] (P : MassiveTree V I)


def loss (r : TreeRadii V I) (i j : I) :=
  2 * P.K i j * (P.dx i j * P.A r.x i j + P.dy i j * P.A r.y i j) +
  (P.K i j * P.D i j + |P.B i j - P.B j i|) * (r.energy i + r.energy j)

omit [Fintype V] [DecidableEq V] in
theorem signs (i j : I) : 0 ≤ P.K i j ∧ 0 ≤ P.B i j ∧ 0 ≤ P.B j i :=
  ⟨(mul_pos (P.hq i) (P.hq j)).le,
    div_nonneg (mul_nonneg (P.hμ i) (P.hq j).le) (P.hq i).le,
    div_nonneg (mul_nonneg (P.hμ j) (P.hq i).le) (P.hq j).le⟩

theorem loss_sufficient (r : TreeRadii V I) (hr : r.Nonneg) (i j : I) (ε : ℝ)
    (hl : P.loss r i j ≤ ε * P.cross i j) :
    (1-ε)*P.cross i j ≤ P.lower r i j := by
  obtain ⟨hk,hb,hc⟩ := P.signs i j
  have hx : 0 ≤ P.A r.x i j := P.tree.pathRadius_nonneg _ hr.2.2.1 _ _
  have hy : 0 ≤ P.A r.y i j := P.tree.pathRadius_nonneg _ hr.2.2.2.1 _ _
  have hd : 0 ≤ P.D i j := by unfold D; positivity
  have hL : 0 ≤ P.L r i j := by unfold L; positivity
  have hi := hr.2.2.2.2 i
  have hj := hr.2.2.2.2 j
  obtain ⟨u,v,hu,hv,_,eq⟩ := (massive_boundary_minimum _ _ _ _ _ _ hk hb hc hL hi hj).2
  let H := 2 * P.K i j * (P.dx i j * P.A r.x i j + P.dy i j * P.A r.y i j)
  have ha : P.K i j * P.D i j - H ≤ P.K i j * P.L r i j := by
    have h := mul_le_mul_of_nonneg_left (add_le_add
      (square_angular_loss (P.dx i j) (P.A r.x i j) (abs_nonneg _))
      (square_angular_loss (P.dy i j) (P.A r.y i j) (abs_nonneg _))) hk
    unfold H D L
    linarith only [h]
  have h := lower_massive_energy_estimate _ _ _ _ H _ _ u v hk hb hc hd
    (by unfold H dx dy; positivity) hL (add_nonneg hi hj)
    (by linarith [(abs_le.mp hu).1, (abs_le.mp hv).1])
    ((abs_sub _ _).trans (by linarith)) ha
  rw [P.lower_formula, ← eq, sub_mul, one_mul]
  rw [← P.reference] at h
  exact (sub_le_sub_left hl _).trans h

theorem universal_lower [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    (i j : I) (hne : i ≠ j) (ε : ℝ) (hl : P.loss r i j ≤ ε * P.cross i j)
    (e : TreeErrors V I) (he : r.Admits e) :
    (1-ε) * P.cross i j ≤ P.changed e i j :=
  (P.loss_sufficient r hr i j ε hl).trans ((P.extrema r hr i j hne).1 e he).1

def corner (r : TreeRadii V I) (i j : I) (s t : Bool) :=
  massiveEnergy (P.K i j) (P.B i j) (P.B j i) (P.U r i j)
    (radiusSign s * r.energy i) (radiusSign t * r.energy j)

theorem corners_exact (r : TreeRadii V I) (i j : I) (d : ℝ) :
    P.upper r i j ≤ d ↔ ∀ s t, P.corner r i j s t ≤ d := by
  rw [P.upper_formula]
  simp [cornerMaximum, corner, radiusSign, Bool.forall_bool]

theorem sufficient (r : TreeRadii V I) (hr : r.Nonneg) (i j : I) (ε : ℝ)
    (hc : ∀ s t, P.corner r i j s t ≤ (1+ε)*P.cross i j)
    (hl : P.loss r i j ≤ ε*P.cross i j) : P.criterion r ε i j :=
  ⟨(P.corners_exact _ _ _ _).mpr hc, P.loss_sufficient r hr i j ε hl⟩

end
end PhysCompress.MassiveTree
