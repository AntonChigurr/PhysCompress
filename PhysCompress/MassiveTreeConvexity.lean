module

public import PhysCompress.MassiveTreeLoss

@[expose] public section

namespace PhysCompress.MassiveTree

noncomputable section

open Set TreeEvent

theorem tilted_square {E J : Type*} [AddCommGroup E] [Module ℝ E] [Fintype J]
    (w : J → ℝ) (a : J → E → ℝ) (f : E → ℝ)
    (hw : ∀ j, 0 ≤ w j) (ha : ∀ j, PreservesBlend (a j)) (hf : PreservesBlend f) :
    ConvexOn ℝ univ (fun z => Real.exp (f z) * (∑ j, w j * Real.exp (a j z)) ^ 2) := by
  by_cases hp : ∃ j, 0 < w j
  · obtain ⟨j,hj⟩ := hp
    let S := fun z => ∑ k, w k * Real.exp (a k z)
    have hs (z : E) : 0 < S z :=
      exp_sum_pos Finset.univ w a (fun k _ => hw k) ⟨j,Finset.mem_univ _,hj⟩ z
    have hl : ConvexOn ℝ univ (fun z => Real.log (S z)) :=
      finite_log_sum_exp_convex Finset.univ w a (fun k _ => hw k)
        ⟨j,Finset.mem_univ _,hj⟩ (fun k _ => ha k)
    let g := fun z => f z + (Real.log (S z) + Real.log (S z))
    have hc : ConvexOn ℝ univ g := by
      have cf : ConvexOn ℝ univ f := ⟨convex_univ, fun x _ y _ a b _ _ h => (hf x y a b h).le⟩
      exact cf.add (hl.add hl)
    have ce : ConvexOn ℝ univ (fun z => Real.exp (g z)) := by
      refine ⟨convex_univ, ?_⟩
      intro x hx y hy a b h₁ h₂ hab
      exact (Real.exp_le_exp.mpr (hc.2 hx hy h₁ h₂ hab)).trans
        (convexOn_exp.2 (mem_univ (g x)) (mem_univ (g y)) h₁ h₂ hab)
    have eq (z : E) : Real.exp (g z) = Real.exp (f z) * S z ^ 2 := by
      unfold g
      rw [ Real.exp_add, Real.exp_add, Real.exp_log (hs z), pow_two]
    simpa only [eq] using ce
  · push Not at hp
    have hz (j : J) := le_antisymm (hp j) (hw j)
    simpa [hz] using (convexOn_const (0:ℝ) (convex_univ : Convex ℝ (univ : Set E)))

variable {V I : Type*}

abbrev Plan (V I : Type*) := Parameter V I → ℝ

def radii (active : Parameter V I → Bool) (z : Plan V I) : TreeRadii V I :=
  { logRadii active z with energy := fun i => if active (.inr i) then z (.inr i) else 0 }

theorem energy_affine (active : Parameter V I → Bool) (i : I) :
    PreservesBlend (fun z => (radii active z).energy i) := by
  intro x y a b _
  by_cases h : active (.inr i) <;> simp [radii,h]

variable [Fintype V] [DecidableEq V] (P : MassiveTree V I)

theorem angular_convex (active : Parameter V I → Bool) (i j : I)
    (f : Plan V I → ℝ) (hf : PreservesBlend f) :
    ConvexOn ℝ univ (fun z => Real.exp (f z) * P.U (radii active z) i j) := by
  have hn (b : Bool) (k : Option V) : 0 ≤ P.pathWeight active i j b k := by
    cases k <;> simp only [pathWeight] <;> split <;> positivity
  have hf' (b : Bool) (k : Option V) : PreservesBlend (pathRate b k : Plan V I → ℝ) := by
    cases k
    · exact blend_const 0
    · intro x y a c _; rfl
  have expand (b : Bool) (z : Plan V I) :
      (∑ k, P.pathWeight active i j b k * Real.exp (pathRate b k z)) =
        P.pathWeight active i j b none + ∑ v : V,
          |P.tree.pathSign (P.vertex i) (P.vertex j) v| *
            selectedRadius (active (.inl (b, some v))) (z (.inl (b, some v))) := by
    rw [Fintype.sum_option]
    simp only [pathRate, Real.exp_zero, mul_one]
    congr 1
    apply Finset.sum_congr rfl
    intro v _
    cases ha : active (.inl (b, some v)) <;> simp [pathWeight, selectedRadius, ha]
  have h := (tilted_square _ _ f (hn false) (hf' false) hf).add
    (tilted_square _ _ f (hn true) (hf' true) hf)
  simp only [expand, Pi.add_def] at h
  simp only [U, mul_add]
  exact h

theorem corner_convex (active : Parameter V I → Bool) (i j : I) (s t : Bool) :
    ConvexOn ℝ univ (fun z => P.corner (radii active z) i j s t) := by
  obtain ⟨hk,hb,hc⟩ := P.signs i j
  have u := (energy_affine active i).mul_const (radiusSign s)
  have v := (energy_affine active j).mul_const (radiusSign t)
  have h := ((ConvexOn.smul hk (P.angular_convex active i j _ (u.add v))).add
    (ConvexOn.smul hb (v.add (u.mul_const (-1))).exp_convex)).add
      (ConvexOn.smul hc (u.add (v.mul_const (-1))).exp_convex)
  simpa only [corner, massiveEnergy, Pi.add_def, Pi.smul_def, smul_eq_mul,
    neg_one_mul, sub_eq_add_neg, mul_assoc] using h

theorem path_convex (active : Parameter V I → Bool) (i j : I) (b : Bool) :
    ConvexOn ℝ univ (fun z : Plan V I => P.A
      (fun v => selectedRadius (active (.inl (b,some v))) (z (.inl (b,some v)))) i j) := by
  refine ⟨convex_univ, ?_⟩
  intro x hx y hy a c ha hc hab
  simp only [A, RootedTree.pathRadius, smul_eq_mul, Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  intro v _
  have h := (selectedRadius_convex (.inl (b, some v)) (active (.inl (b,some v)))).2 hx hy ha hc hab
  simp only [smul_eq_mul] at h
  exact (mul_le_mul_of_nonneg_left h (abs_nonneg _)).trans_eq (by ring)

theorem loss_convex (active : Parameter V I → Bool) (i j : I) :
    ConvexOn ℝ univ (fun z => P.loss (radii active z) i j) := by
  have hk := (P.signs i j).1
  have cx := ConvexOn.smul (show 0 ≤ P.dx i j from abs_nonneg _) (P.path_convex active i j false)
  have cy := ConvexOn.smul (show 0 ≤ P.dy i j from abs_nonneg _) (P.path_convex active i j true)
  have h := ConvexOn.smul (show 0 ≤ 2*P.K i j by positivity) (cx.add cy)
  have aff := ((energy_affine active i).add (energy_affine active j)).mul_const
    (P.K i j * P.D i j + |P.B i j - P.B j i|)
  exact h.add ⟨convex_univ, fun x _ y _ a b _ _ hab => (aff x y a b hab).le⟩

def feasible (active : Parameter V I → Bool) (ε : ℝ) (cap : Bool → V → ℝ)
    (ec : I → ℝ) : Set (Plan V I) :=
  {z | (∀ i, active (.inr i) = true → 0 < z (.inr i)) ∧
    (∀ i, (radii active z).energy i ≤ ec i) ∧
    (∀ b v, P.coordinateLog active b v z ≤ cap b v) ∧
    (∀ i j, i ≠ j →
      (∀ s t, P.corner (radii active z) i j s t ≤ (1+ε)*P.cross i j) ∧
      P.loss (radii active z) i j ≤ ε*P.cross i j)}

theorem feasible_convex (active : Parameter V I → Bool) (ε : ℝ) (cap : Bool → V → ℝ)
    (ec : I → ℝ) : Convex ℝ (P.feasible active ε cap ec) := by
  intro x hx y hy a b ha hb hab
  have preserve (f : Plan V I → ℝ) (hf : ConvexOn ℝ univ f) (d : ℝ)
      (hx : f x ≤ d) (hy : f y ≤ d) : f (a • x + b • y) ≤ d := by
    apply (hf.2 (mem_univ _) (mem_univ _) ha hb hab).trans
    simp only [smul_eq_mul]
    simpa [← add_mul, hab] using add_le_add
      (mul_le_mul_of_nonneg_left hx ha) (mul_le_mul_of_nonneg_left hy hb)
  refine ⟨?_, ?_, fun k v => preserve _ (P.coordinateLog_convex active k v) _
    (hx.2.2.1 k v) (hy.2.2.1 k v), ?_⟩
  · intro i hi
    change 0 < a*x (.inr i) + b*y (.inr i)
    rcases ha.eq_or_lt with h|h
    · exact add_pos_of_nonneg_of_pos (mul_nonneg ha (hx.1 i hi).le)
        (mul_pos (by linarith) (hy.1 i hi))
    · exact add_pos_of_pos_of_nonneg (mul_pos h (hx.1 i hi)) (mul_nonneg hb (hy.1 i hi).le)
  · intro i
    exact preserve (fun z => (radii active z).energy i) ⟨convex_univ, fun x _ y _ a b _ _ h => (energy_affine active i x y a b h).le⟩
      _ (hx.2.1 i) (hy.2.1 i)
  · intro i j h
    have l := hx.2.2.2 i j h
    have r := hy.2.2.2 i j h
    exact ⟨fun s t => preserve _ (P.corner_convex active i j s t) _ (l.1 s t) (r.1 s t),
      preserve _ (P.loss_convex active i j) _ l.2 r.2⟩

theorem feasible_sound (active : Parameter V I → Bool) (ε : ℝ) (cap : Bool → V → ℝ)
    (ec : I → ℝ) (z : Plan V I) (hz : z ∈ P.feasible active ε cap ec) :
    (radii active z).Nonneg ∧ (∀ i j, i ≠ j → P.criterion (radii active z) ε i j) ∧
    ∀ e, (radii active z).Admits e → P.WithCoordinateCaps (radii active z) (cap false) (cap true) e := by
  have hr : (radii active z).Nonneg := by
    refine ⟨selectedRadius_nonneg _ _, selectedRadius_nonneg _ _,
      fun _ => selectedRadius_nonneg _ _, fun _ => selectedRadius_nonneg _ _, ?_⟩
    intro i
    by_cases h : active (.inr i) = true
    · simpa [radii,h] using (hz.1 i h).le
    · simp [radii,h]
  refine ⟨hr, fun i j h => P.sufficient _ hr i j ε (hz.2.2.2 i j h).1 (hz.2.2.2 i j h).2, ?_⟩
  intro e he
  apply (P.caps_redundant _ _ _ e ?_ ?_).mpr he
  · intro v
    simpa only [TreeEvent.coordinateLog_radius, Bool.false_eq_true, ite_false, radii] using hz.2.2.1 false v
  · intro v
    simpa only [TreeEvent.coordinateLog_radius, ite_true, radii] using hz.2.2.1 true v

theorem exact_coordinate (r : TreeRadii V I) (hr : r.Nonneg) (v : V) (x : ℝ) :
    (∃ e, r.Admits e ∧ P.correctedX e v - P.x v = x) ↔
      |x| ≤ P.tree.coordinateRadius r.rootX r.x v := by
  rw [← P.tree.coordinate_image P.x _ _ _ hr.1 hr.2.2.1 x]
  constructor
  · rintro ⟨e,he,h⟩
    exact ⟨e.rootX,e.x,he.1,he.2.2.1,h⟩
  · rintro ⟨a,b,ha,hb,h⟩
    exact ⟨⟨a,0,b,fun _ => 0,fun _ => 0⟩,
      ⟨ha, by simpa using hr.2.1, hb, fun k => by simpa using hr.2.2.2.1 k,
        fun i => by simpa using hr.2.2.2.2 i⟩,h⟩

end
end PhysCompress.MassiveTree
