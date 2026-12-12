module

public import PhysCompress.PathExtrema
public import PhysCompress.RobustCertificate

@[expose] public section

namespace PhysCompress

noncomputable section

structure TreeEvent (V I : Type*) where
  tree : RootedTree V
  vertex : I → V
  x : V → ℝ
  y : V → ℝ
  q : I → ℝ

structure TreeRadii (V I : Type*) where
  rootX : ℝ
  rootY : ℝ
  x : V → ℝ
  y : V → ℝ
  energy : I → ℝ

structure TreeErrors (V I : Type*) where
  rootX : ℝ
  rootY : ℝ
  x : V → ℝ
  y : V → ℝ
  energy : I → ℝ

variable {V I : Type*} [Fintype V] [DecidableEq V]

def TreeRadii.Nonneg (r : TreeRadii V I) : Prop :=
  0 ≤ r.rootX ∧ 0 ≤ r.rootY ∧ (∀ v, 0 ≤ r.x v) ∧ (∀ v, 0 ≤ r.y v) ∧
    (∀ i, 0 ≤ r.energy i)

def TreeRadii.Admits (r : TreeRadii V I) (e : TreeErrors V I) : Prop :=
  |e.rootX| ≤ r.rootX ∧ |e.rootY| ≤ r.rootY ∧ (∀ v, |e.x v| ≤ r.x v) ∧
    (∀ v, |e.y v| ≤ r.y v) ∧ (∀ i, |e.energy i| ≤ r.energy i)

namespace TreeEvent

variable (P : TreeEvent V I)

def original (i : I) : FourMomentum := massless (P.q i) (P.x (P.vertex i)) (P.y (P.vertex i))

def correctedX (e : TreeErrors V I) (v : V) : ℝ :=
  P.tree.restore (P.x P.tree.root + e.rootX) (fun k => P.tree.residual P.x k + e.x k) v

def correctedY (e : TreeErrors V I) (v : V) : ℝ :=
  P.tree.restore (P.y P.tree.root + e.rootY) (fun k => P.tree.residual P.y k + e.y k) v

def reconstructed (e : TreeErrors V I) (i : I) : FourMomentum :=
  massless (P.q i * Real.exp (e.energy i)) (P.correctedX e (P.vertex i))
    (P.correctedY e (P.vertex i))

/-- Surrogate pair with the full signed-path radius placed on the first endpoint. -/
def proxy (r : TreeRadii V I) (i j : I) : ChartParticle :=
  ⟨P.q i, P.x (P.vertex i), P.y (P.vertex i), r.energy i,
    P.tree.pathRadius r.x (P.vertex i) (P.vertex j),
    P.tree.pathRadius r.y (P.vertex i) (P.vertex j)⟩

def endpoint (r : TreeRadii V I) (j : I) : ChartParticle :=
  ⟨P.q j, P.x (P.vertex j), P.y (P.vertex j), r.energy j, 0, 0⟩

def criterion (r : TreeRadii V I) (ε : ℝ) (i j : I) : Prop :=
  NullCriterion (P.proxy r i j) (P.endpoint r j) ε

def pair (e : TreeErrors V I) (i j : I) : ℝ :=
  2 * minkowski (P.reconstructed e i) (P.reconstructed e j)

theorem criterion_formula (r : TreeRadii V I) (ε : ℝ) (i j : I) :
    P.criterion r ε i j ↔
      Real.exp (r.energy i + r.energy j) *
        ((|P.x (P.vertex i) - P.x (P.vertex j)| + P.tree.pathRadius r.x (P.vertex i) (P.vertex j)) ^ 2 +
         (|P.y (P.vertex i) - P.y (P.vertex j)| + P.tree.pathRadius r.y (P.vertex i) (P.vertex j)) ^ 2) ≤
      (1 + ε) * ((P.x (P.vertex i) - P.x (P.vertex j)) ^ 2 +
        (P.y (P.vertex i) - P.y (P.vertex j)) ^ 2) := by
  simp [criterion, NullCriterion, angularUpper, referenceAngular, angularSq, unchanged, proxy, endpoint]

omit [Fintype V] in
def WithCoordinateCaps (r : TreeRadii V I) (cx cy : V → ℝ) (e : TreeErrors V I) : Prop :=
  r.Admits e ∧ ∀ v, |P.correctedX e v - P.x v| ≤ cx v ∧ |P.correctedY e v - P.y v| ≤ cy v

omit [Fintype V] in
theorem caps_redundant (r : TreeRadii V I) (cx cy : V → ℝ) (e : TreeErrors V I)
    (hx : ∀ v, P.tree.coordinateRadius r.rootX r.x v ≤ cx v)
    (hy : ∀ v, P.tree.coordinateRadius r.rootY r.y v ≤ cy v) :
    P.WithCoordinateCaps r cx cy e ↔ r.Admits e := by
  constructor
  · exact And.left
  · intro h
    exact ⟨h, fun v => ⟨P.tree.coordinate_cap P.x _ _ r.x v (hx v) _ e.x h.1 h.2.2.1,
      P.tree.coordinate_cap P.y _ _ r.y v (hy v) _ e.y h.2.1 h.2.2.2.1⟩⟩

theorem pair_reference (r : TreeRadii V I) (i j : I) :
    nullReference (P.proxy r i j) (P.endpoint r j) =
      2 * minkowski (P.original i) (P.original j) := by
  simp [nullReference, nullPairSq, reconstruct_null_unchanged, proxy, endpoint, original]

theorem pair_simulation (r : TreeRadii V I) (e : TreeErrors V I) (i j : I)
    (u v : Perturbation) (hu : u.energy = e.energy i) (hv : v.energy = e.energy j)
    (hx : u.x - v.x = P.tree.pathError (P.vertex i) (P.vertex j) e.x)
    (hy : u.y - v.y = P.tree.pathError (P.vertex i) (P.vertex j) e.y) :
    P.pair e i j = nullPairSq (P.proxy r i j) (P.endpoint r j) u v := by
  have X := P.tree.pair_error P.x e.rootX e.x (P.vertex i) (P.vertex j)
  have Y := P.tree.pair_error P.y e.rootY e.y (P.vertex i) (P.vertex j)
  change (P.correctedX e _ - P.correctedX e _) - _ = _ at X
  change (P.correctedY e _ - P.correctedY e _) - _ = _ at Y
  rw [null_pair_formula, pair, reconstructed, reconstructed, massless_pair_identity, hu, hv,
    Real.exp_add]
  simp only [angularSq, proxy, endpoint]
  rw [show P.correctedX e (P.vertex i) - P.correctedX e (P.vertex j) =
    P.x (P.vertex i) + u.x - (P.x (P.vertex j) + v.x) by linarith,
    show P.correctedY e (P.vertex i) - P.correctedY e (P.vertex j) =
    P.y (P.vertex i) + u.y - (P.y (P.vertex j) + v.y) by linarith]
  ring

theorem forward_simulation (r : TreeRadii V I) (hr : r.Nonneg) (e : TreeErrors V I)
    (he : r.Admits e) (i j : I) :
    ∃ u v, (P.proxy r i j).Admits u ∧ (P.endpoint r j).Admits v ∧
      P.pair e i j = nullPairSq (P.proxy r i j) (P.endpoint r j) u v := by
  let ex := P.tree.pathError (P.vertex i) (P.vertex j) e.x
  let ey := P.tree.pathError (P.vertex i) (P.vertex j) e.y
  have hx := (P.tree.path_image r.x hr.2.2.1 (P.vertex i) (P.vertex j) ex).mp
    ⟨e.x, he.2.2.1, rfl⟩
  have hy := (P.tree.path_image r.y hr.2.2.2.1 (P.vertex i) (P.vertex j) ey).mp
    ⟨e.y, he.2.2.2.1, rfl⟩
  exact ⟨⟨e.energy i, ex, ey⟩, ⟨e.energy j, 0, 0⟩,
    ⟨he.2.2.2.2 i, hx, hy⟩, ⟨he.2.2.2.2 j, by simp [endpoint], by simp [endpoint]⟩,
    P.pair_simulation r e i j _ _ rfl rfl (sub_zero _) (sub_zero _)⟩

theorem backward_simulation [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    (i j : I) (hij : i ≠ j) (u v : Perturbation)
    (hu : (P.proxy r i j).Admits u) (hv : (P.endpoint r j).Admits v) :
    ∃ e : TreeErrors V I, r.Admits e ∧
      P.pair e i j = nullPairSq (P.proxy r i j) (P.endpoint r j) u v := by
  have vx : v.x = 0 := abs_nonpos_iff.mp hv.2.1
  have vy : v.y = 0 := abs_nonpos_iff.mp hv.2.2
  obtain ⟨ex, ey, hex, hey, hx, hy⟩ :=
    (P.tree.axes_image r.x r.y hr.2.2.1 hr.2.2.2.1 (P.vertex i) (P.vertex j)
      (u.x - v.x) (u.y - v.y)).mpr
        ⟨by simpa [vx, proxy] using hu.2.1, by simpa [vy, proxy] using hu.2.2⟩
  let en := fun k => if k = i then u.energy else if k = j then v.energy else 0
  let e : TreeErrors V I := ⟨0, 0, ex, ey, en⟩
  refine ⟨e, ⟨by simpa [e] using hr.1, by simpa [e] using hr.2.1, hex, hey, ?_⟩, ?_⟩
  · intro k
    by_cases hki : k = i
    · subst k; simpa [e, en, proxy] using hu.1
    · by_cases hkj : k = j
      · subst k; simpa [e, en, hij.symm, endpoint] using hv.1
      · simpa [e, en, hki, hkj] using hr.2.2.2.2 k
  · exact P.pair_simulation r e i j u v (by simp [e, en])
      (by simp [e, en, hij.symm]) hx.symm hy.symm

theorem pair_extrema [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    (i j : I) (hi : 0 < P.q i) (hj : 0 < P.q j) (hij : i ≠ j) :
    let p := P.proxy r i j
    let t := P.endpoint r j
    (∀ e, r.Admits e → nullMinimum p t ≤ P.pair e i j ∧ P.pair e i j ≤ nullMaximum p t) ∧
    ∀ upper : Bool, ∃ e, r.Admits e ∧
      P.pair e i j = if upper then nullMaximum p t else nullMinimum p t := by
  have hp : (P.proxy r i j).Valid :=
    ⟨hi, hr.2.2.2.2 i, P.tree.pathRadius_nonneg _ hr.2.2.1 _ _,
      P.tree.pathRadius_nonneg _ hr.2.2.2.1 _ _⟩
  have ht : (P.endpoint r j).Valid := ⟨hj, hr.2.2.2.2 j, le_rfl, le_rfl⟩
  constructor
  · intro e he
    obtain ⟨u, v, hu, hv, heq⟩ := P.forward_simulation r hr e he i j
    rw [heq]
    exact null_bounds _ _ hp ht _ _ hu hv
  · intro upper
    obtain ⟨u, v, hu, hv, heq⟩ := null_attainment _ _ hp ht upper
    obtain ⟨e, he, heq'⟩ := P.backward_simulation r hr i j hij u v hu hv
    exact ⟨e, he, heq'.trans heq⟩

theorem upward_dominance (r : TreeRadii V I) (hr : r.Nonneg)
    (i j : I) (hi : 0 < P.q i) (hj : 0 < P.q j) :
    let p := P.proxy r i j
    let t := P.endpoint r j
    nullReference p t - nullMinimum p t ≤ nullMaximum p t - nullReference p t :=
  null_error_dominance _ _ ⟨hi, hr.2.2.2.2 i, P.tree.pathRadius_nonneg _ hr.2.2.1 _ _,
      P.tree.pathRadius_nonneg _ hr.2.2.2.1 _ _⟩ ⟨hj, hr.2.2.2.2 j, le_rfl, le_rfl⟩

theorem pair_robust_iff [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    (ε : ℝ) (i j : I) (hi : 0 < P.q i) (hj : 0 < P.q j) (hij : i ≠ j) :
    (∀ e, r.Admits e → |P.pair e i j - 2 * minkowski (P.original i) (P.original j)| ≤
      ε * (2 * minkowski (P.original i) (P.original j))) ↔ P.criterion r ε i j := by
  rw [← P.pair_reference r i j]
  have hp : (P.proxy r i j).Valid :=
    ⟨hi, hr.2.2.2.2 i, P.tree.pathRadius_nonneg _ hr.2.2.1 _ _,
      P.tree.pathRadius_nonneg _ hr.2.2.2.1 _ _⟩
  have ht : (P.endpoint r j).Valid := ⟨hj, hr.2.2.2.2 j, le_rfl, le_rfl⟩
  rw [criterion, ← null_robust_iff _ _ ε hp ht]
  constructor
  · intro h u v hu hv
    obtain ⟨e, he, heq⟩ := P.backward_simulation r hr i j hij u v hu hv
    simpa only [heq] using h e he
  · intro h e he
    obtain ⟨u, v, hu, hv, heq⟩ := P.forward_simulation r hr e he i j
    rw [heq]
    exact h u v hu hv

theorem event_robust_iff [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    (ε : ℝ) (U : Finset I) (hq : ∀ i ∈ U, 0 < P.q i) :
    (∀ e, r.Admits e → ∀ s ⊆ U,
      |invariantMassSq s (P.reconstructed e) - invariantMassSq s P.original| ≤
        ε * invariantMassSq s P.original) ↔
    (∀ i ∈ U, ∀ j ∈ U, i ≠ j → P.criterion r ε i j) := by
  have shell (e : TreeErrors V I) :=
    massless_pair_constraints_iff U P.original (P.reconstructed e) ε
      (fun i _ => massless_shell _ _ _) (fun i _ => massless_shell _ _ _)
  have scale (e : TreeErrors V I) (i j : I) :
      (|P.pair e i j - 2 * minkowski (P.original i) (P.original j)| ≤
        ε * (2 * minkowski (P.original i) (P.original j))) ↔
      (|minkowski (P.reconstructed e i) (P.reconstructed e j) -
        minkowski (P.original i) (P.original j)| ≤ ε * minkowski (P.original i) (P.original j)) := by
    rw [pair, ← mul_sub, abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 2)]
    constructor <;> intro h <;> linarith
  constructor
  · intro h i hi j hj hij
    apply (P.pair_robust_iff r hr ε i j (hq i hi) (hq j hj) hij).mp
    intro e he
    exact (scale e i j).mpr ((shell e).mpr (h e he) i hi j hj hij)
  · intro h e he
    apply (shell e).mp
    intro i hi j hj hij
    exact (scale e i j).mp
      ((P.pair_robust_iff r hr ε i j (hq i hi) (hq j hj) hij).mpr (h i hi j hj hij) e he)

end TreeEvent
end
end PhysCompress
