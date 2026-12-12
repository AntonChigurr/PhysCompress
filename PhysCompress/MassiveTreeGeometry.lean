module

public import PhysCompress.MassSquaredGeometry
public import PhysCompress.CorrelatedCertificate
public import PhysCompress.MassiveGuarantee

@[expose] public section

namespace PhysCompress

noncomputable section

structure MassiveTree (V I : Type*) extends TreeEvent V I where
  μ : I → ℝ
  hq : ∀ i, 0 < q i
  hμ : ∀ i, 0 ≤ μ i

namespace MassiveTree

variable {V I : Type*} (P : MassiveTree V I)

def m (i : I) := Real.sqrt (P.μ i)

theorem mass_eq (i : I) : P.m i ^ 2 = P.μ i := Real.sq_sqrt (P.hμ i)

def source (i : I) :=
  muMomentum (P.q i) (P.x (P.vertex i)) (P.y (P.vertex i)) (P.μ i)

def cross (i j : I) := 2 * minkowski (P.source i) (P.source j)

theorem source_shell (i : I) :
    FutureCausal (P.source i) ∧ minkowski (P.source i) (P.source i) = P.μ i :=
  ⟨mu_future (P.hq i) (P.hμ i) _ _, mu_shell (P.hq i) _ _ _⟩

theorem cross_nonneg (i j : I) : 0 ≤ P.cross i j :=
  mul_nonneg (by norm_num) (minkowski_nonneg _ _ (P.source_shell i).1 (P.source_shell j).1)

theorem pair_total [DecidableEq I] (i j : I) (hne : i ≠ j) :
    invariantMassSq {i,j} P.source = P.μ i + P.μ j + P.cross i j := by
  rw [invariantMassSq_pair _ i j hne, (P.source_shell i).2, (P.source_shell j).2]
  rfl

variable [DecidableEq V]

def restored (e : TreeErrors V I) (i : I) :=
  muMomentum (P.q i * Real.exp (e.energy i)) (P.correctedX e (P.vertex i))
    (P.correctedY e (P.vertex i)) (P.μ i)

def changed (e : TreeErrors V I) (i j : I) := 2 * minkowski (P.restored e i) (P.restored e j)

theorem restored_shell (e : TreeErrors V I) (i : I) :
    FutureCausal (P.restored e i) ∧ minkowski (P.restored e i) (P.restored e i) = P.μ i :=
  ⟨mu_future (mul_pos (P.hq i) (Real.exp_pos _)) (P.hμ i) _ _,
   mu_shell (mul_pos (P.hq i) (Real.exp_pos _)) _ _ _⟩

variable [Fintype V]

theorem pair_simulation (r : TreeRadii V I) (e : TreeErrors V I) (i j : I)
    (u v : Perturbation) (hu : u.energy = e.energy i) (hv : v.energy = e.energy j)
    (hx : u.x - v.x = P.tree.pathError (P.vertex i) (P.vertex j) e.x)
    (hy : u.y - v.y = P.tree.pathError (P.vertex i) (P.vertex j) e.y) :
    P.changed e i j = massivePairSq (P.proxy r i j) (P.endpoint r j) (P.m i) (P.m j) u v := by
  have X := P.tree.pair_error P.x e.rootX e.x (P.vertex i) (P.vertex j)
  have Y := P.tree.pair_error P.y e.rootY e.y (P.vertex i) (P.vertex j)
  change (P.correctedX e _ - P.correctedX e _) - _ = _ at X
  change (P.correctedY e _ - P.correctedY e _) - _ = _ at Y
  have hi := mul_pos (P.hq i) (Real.exp_pos (e.energy i))
  have hj := mul_pos (P.hq j) (Real.exp_pos (e.energy j))
  rw [changed, restored, restored, mu_cross hi hj, massivePairSq, reconstruct, reconstruct]
  simp only [TreeEvent.proxy, TreeEvent.endpoint, hu, hv]
  rw [massive_pair_identity _ _ _ _ _ _ _ _ hi.ne' hj.ne', P.mass_eq, P.mass_eq]
  rw [show P.correctedX e (P.vertex i) - P.correctedX e (P.vertex j) =
    P.x (P.vertex i) + u.x - (P.x (P.vertex j) + v.x) by linarith,
    show P.correctedY e (P.vertex i) - P.correctedY e (P.vertex j) =
    P.y (P.vertex i) + u.y - (P.y (P.vertex j) + v.y) by linarith]
  ring

theorem forward_simulation (r : TreeRadii V I) (hr : r.Nonneg) (e : TreeErrors V I)
    (he : r.Admits e) (i j : I) :
    ∃ u v, (P.proxy r i j).Admits u ∧ (P.endpoint r j).Admits v ∧
      P.changed e i j = massivePairSq (P.proxy r i j) (P.endpoint r j) (P.m i) (P.m j) u v := by
  let ex := P.tree.pathError (P.vertex i) (P.vertex j) e.x
  let ey := P.tree.pathError (P.vertex i) (P.vertex j) e.y
  have hx := (P.tree.path_image r.x hr.2.2.1 (P.vertex i) (P.vertex j) ex).mp
    ⟨e.x, he.2.2.1, rfl⟩
  have hy := (P.tree.path_image r.y hr.2.2.2.1 (P.vertex i) (P.vertex j) ey).mp
    ⟨e.y, he.2.2.2.1, rfl⟩
  exact ⟨⟨e.energy i, ex, ey⟩, ⟨e.energy j, 0, 0⟩,
    ⟨he.2.2.2.2 i, hx, hy⟩, ⟨he.2.2.2.2 j, by simp [TreeEvent.endpoint], by simp [TreeEvent.endpoint]⟩,
    P.pair_simulation r e i j _ _ rfl rfl (sub_zero _) (sub_zero _)⟩

theorem backward_simulation [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    (i j : I) (hij : i ≠ j) (u v : Perturbation)
    (hu : (P.proxy r i j).Admits u) (hv : (P.endpoint r j).Admits v) :
    ∃ e : TreeErrors V I, r.Admits e ∧
      e.energy i = u.energy ∧ e.energy j = v.energy ∧
      P.tree.pathError (P.vertex i) (P.vertex j) e.x = u.x - v.x ∧
      P.tree.pathError (P.vertex i) (P.vertex j) e.y = u.y - v.y ∧
      P.changed e i j = massivePairSq (P.proxy r i j) (P.endpoint r j) (P.m i) (P.m j) u v := by
  have vx : v.x = 0 := abs_nonpos_iff.mp hv.2.1
  have vy : v.y = 0 := abs_nonpos_iff.mp hv.2.2
  obtain ⟨ex, ey, hex, hey, hx, hy⟩ :=
    (P.tree.axes_image r.x r.y hr.2.2.1 hr.2.2.2.1 (P.vertex i) (P.vertex j)
      (u.x - v.x) (u.y - v.y)).mpr
        ⟨by simpa [vx, TreeEvent.proxy] using hu.2.1, by simpa [vy, TreeEvent.proxy] using hu.2.2⟩
  let en := fun k => if k = i then u.energy else if k = j then v.energy else 0
  let e : TreeErrors V I := ⟨0, 0, ex, ey, en⟩
  refine ⟨e, ⟨by simpa [e] using hr.1, by simpa [e] using hr.2.1, hex, hey, ?_⟩,
    by simp [e,en], by simp [e,en,hij.symm], hx, hy, ?_⟩
  · intro k
    by_cases hki : k = i
    · subst k; simpa [e, en, TreeEvent.proxy] using hu.1
    · by_cases hkj : k = j
      · subst k; simpa [e, en, hij.symm, TreeEvent.endpoint] using hv.1
      · simpa [e, en, hki, hkj] using hr.2.2.2.2 k
  · exact P.pair_simulation r e i j u v (by simp [e, en])
      (by simp [e, en, hij.symm]) hx.symm hy.symm


end MassiveTree

end
end PhysCompress
