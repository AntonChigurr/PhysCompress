module

public import PhysCompress.ConvexAllocation
public import PhysCompress.MassiveExtrema

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

variable {ι : Type*}

def allocateMixed (p : ι → NominalParticle) (z : LogAllocation ι) (i : ι) : ChartParticle :=
  ⟨(p i).q, (p i).x, (p i).y, z (i, 0), Real.exp (z (i, 1)), Real.exp (z (i, 2))⟩

def mixedDomain : Set (LogAllocation ι) := {z | ∀ i, 0 < z (i, 0)}

def massiveK (p : ι → NominalParticle) (i j : ι) : ℝ := (p i).q * (p j).q

def massiveB (p : ι → NominalParticle) (m : ι → ℝ) (i j : ι) : ℝ :=
  (m i) ^ 2 * (p j).q / (p i).q

def massiveC (p : ι → NominalParticle) (m : ι → ℝ) (i j : ι) : ℝ :=
  massiveB p m j i

def massiveReference (p : ι → NominalParticle) (m : ι → ℝ) (i j : ι) : ℝ :=
  massiveK p i j * separation p i j + massiveB p m i j + massiveC p m i j

def radiusSign (s : Bool) : ℝ := if s then 1 else -1

def mixedCorner (p : ι → NominalParticle) (m : ι → ℝ) (i j : ι) (s t : Bool)
    (z : LogAllocation ι) : ℝ :=
  massiveEnergy (massiveK p i j) (massiveB p m i j) (massiveC p m i j) (pairQ p i j z)
    (radiusSign s * z (i, 0)) (radiusSign t * z (j, 0))

def mixedCornerLog (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ)
    (i j : ι) (s t : Bool) (z : LogAllocation ι) : ℝ :=
  Real.log (mixedCorner p m i j s t z) - Real.log ((1 + ε) * massiveReference p m i j)

def angularLoss (p : ι → NominalParticle) (i j : ι) (z : LogAllocation ι) : ℝ :=
  2 * massiveK p i j *
    (|(p i).x - (p j).x| * (Real.exp (z (i, 1)) + Real.exp (z (j, 1))) +
     |(p i).y - (p j).y| * (Real.exp (z (i, 2)) + Real.exp (z (j, 2))))

def mixedLowerLoss (p : ι → NominalParticle) (m : ι → ℝ) (i j : ι) (z : LogAllocation ι) : ℝ :=
  angularLoss p i j z +
    (massiveK p i j * separation p i j + |massiveB p m i j - massiveC p m i j|) *
      (z (i, 0) + z (j, 0))

def mixedOld (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ) (i j : ι) (z : LogAllocation ι) : Prop :=
  Real.exp (z (i, 0) + z (j, 0)) *
      (massiveK p i j * pairQ p i j z + massiveB p m i j + massiveC p m i j) ≤
    (1 + ε) * massiveReference p m i j

def mixedImproved (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ) (i j : ι)
    (z : LogAllocation ι) : Prop :=
  (∀ s t, mixedCorner p m i j s t z ≤ (1 + ε) * massiveReference p m i j) ∧
    mixedLowerLoss p m i j z ≤ ε * massiveReference p m i j

theorem massive_coeff_signs (p : ι → NominalParticle) (m : ι → ℝ) (i j : ι)
    (hi : 0 < (p i).q) (hj : 0 < (p j).q) :
    0 < massiveK p i j ∧ 0 ≤ massiveB p m i j ∧ 0 ≤ massiveC p m i j := by
  unfold massiveK massiveB massiveC massiveB
  exact ⟨mul_pos hi hj, div_nonneg (mul_nonneg (sq_nonneg _) hj.le) hi.le,
    div_nonneg (mul_nonneg (sq_nonneg _) hi.le) hj.le⟩

theorem mixed_upper_angular (p : ι → NominalParticle) (i j : ι) (z : LogAllocation ι) :
    angularUpper (allocateMixed p z i) (allocateMixed p z j) = pairQ p i j z :=
  (pairQ_eq_angularUpper p i j z).symm

theorem mixed_reference_physical (p : ι → NominalParticle) (m : ι → ℝ) (i j : ι) (z : LogAllocation ι)
    (hi : 0 < (p i).q) (hj : 0 < (p j).q) :
    massivePairSq (allocateMixed p z i) (allocateMixed p z j) (m i) (m j) unchanged unchanged =
      massiveReference p m i j := by
  rw [massive_pair_formula _ _ _ _ _ _ hi hj]
  have h : angularSq (allocateMixed p z i) (allocateMixed p z j) unchanged unchanged = separation p i j :=
    allocate_reference p z i j
  rw [h]
  simp [massiveEnergy, massiveReference, massiveK, massiveB, massiveC, allocateMixed, unchanged]

theorem mixed_corner_positive (p : ι → NominalParticle) (m : ι → ℝ) (i j : ι)
    (s t : Bool) (z : LogAllocation ι) (hi : 0 < (p i).q) (hj : 0 < (p j).q) :
    0 < mixedCorner p m i j s t z := by
  have ⟨hK, hB, hC⟩ := massive_coeff_signs p m i j hi hj
  have hQ := pairQ_pos p i j z
  unfold mixedCorner massiveEnergy
  positivity

theorem mixed_log_iff_corner (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ)
    (i j : ι) (s t : Bool) (z : LogAllocation ι) (hi : 0 < (p i).q) (hj : 0 < (p j).q)
    (hε : 0 < 1 + ε) (h0 : 0 < massiveReference p m i j) :
    mixedCornerLog p m ε i j s t z ≤ 0 ↔
      mixedCorner p m i j s t z ≤ (1 + ε) * massiveReference p m i j := by
  rw [mixedCornerLog, sub_nonpos]
  exact Real.log_le_log_iff (mixed_corner_positive p m i j s t z hi hj) (mul_pos hε h0)

theorem mixed_corner_log_convex (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ)
    (i j : ι) (s t : Bool) (hi : 0 < (p i).q) (hj : 0 < (p j).q) :
    ConvexOn ℝ univ (mixedCornerLog p m ε i j s t) := by
  let dx := |(p i).x - (p j).x|
  let dy := |(p i).y - (p j).y|
  let u := fun z : LogAllocation ι => radiusSign s * z (i, 0)
  let v := fun z : LogAllocation ι => radiusSign t * z (j, 0)
  let A := fun (k : AngularTerm) (z : LogAllocation ι) =>
    angularRate (z (i, 1)) (z (j, 1)) (z (i, 2)) (z (j, 2)) k
  let c : AngularTerm ⊕ Bool → ℝ := Sum.elim
    (fun k => massiveK p i j * angularWeight dx dy k)
    (fun k => if k then massiveC p m i j else massiveB p m i j)
  let f : AngularTerm ⊕ Bool → LogAllocation ι → ℝ := Sum.elim
    (fun k z => A k z + (u z + v z))
    (fun k z => if k then u z - v z else v z - u z)
  have hu : PreservesBlend u := (blend_coordinate _).mul_const _
  have hv : PreservesBlend v := (blend_coordinate _).mul_const _
  have ⟨hK, hB, hC⟩ := massive_coeff_signs p m i j hi hj
  have h := finite_log_sum_exp_convex Finset.univ c f (by
    intro k _
    rcases k with k | k
    · exact mul_nonneg hK.le (angular_weight_nonneg _ _ (abs_nonneg _) (abs_nonneg _) _)
    · cases k <;> assumption) (by
    refine ⟨Sum.inl (false, 1, 1), Finset.mem_univ _, ?_⟩
    change 0 < massiveK p i j * angularWeight dx dy (false, 1, 1)
    rwa [angular_weight_positive, mul_one]) (by
    intro k _
    rcases k with k | k
    · exact (angular_rate_affine _ _ _ _ (blend_coordinate _) (blend_coordinate _)
        (blend_coordinate _) (blend_coordinate _) k).add (hu.add hv)
    · cases k
      · simpa only [f, Sum.elim_inr, Bool.false_eq_true, ite_false, sub_eq_add_neg, neg_one_mul] using
          hv.add (hu.mul_const (-1))
      · simpa only [f, Sum.elim_inr, ite_true, sub_eq_add_neg, neg_one_mul] using
          hu.add (hv.mul_const (-1)))
  have heq (z : LogAllocation ι) :
      (∑ k, c k * Real.exp (f k z)) = mixedCorner p m i j s t z := by
    rw [Fintype.sum_sum_type, Fintype.sum_bool]
    simp only [c, f, Sum.elim_inl, Sum.elim_inr, Bool.false_eq_true, ite_false, ite_true]
    have hs :
        (∑ k : AngularTerm, massiveK p i j * angularWeight dx dy k *
          Real.exp (A k z + (u z + v z))) =
          massiveK p i j * (∑ k : AngularTerm, angularWeight dx dy k * Real.exp (A k z)) *
            Real.exp (u z + v z) := by
      rw [Finset.mul_sum, Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro k _
      rw [Real.exp_add]
      ring
    rw [hs]
    rw [show (∑ k : AngularTerm, angularWeight dx dy k * Real.exp (A k z)) = pairQ p i j z from
        angular_exp_sum dx dy _ _ _ _]
    unfold mixedCorner massiveEnergy
    dsimp only [u, v]
    ring
  simp only [heq] at h
  refine ⟨convex_univ, ?_⟩
  intro x hx y hy a b ha hb hab
  have hh := h.2 hx hy ha hb hab
  simp only [smul_eq_mul] at hh ⊢
  unfold mixedCornerLog
  nlinarith only [hh, congrArg (fun k => k * Real.log ((1 + ε) * massiveReference p m i j)) hab]

theorem mixed_corners_exact (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ)
    (i j : ι) (z : LogAllocation ι) (hi : 0 < (p i).q) (hj : 0 < (p j).q)
    (hε : 0 < 1 + ε) (h0 : 0 < massiveReference p m i j) :
    (∀ s t, mixedCornerLog p m ε i j s t z ≤ 0) ↔
      massiveMaximum (allocateMixed p z i) (allocateMixed p z j) (m i) (m j) ≤
        (1 + ε) * massiveReference p m i j := by
  simp only [mixed_log_iff_corner p m ε i j _ _ z hi hj hε h0]
  unfold massiveMaximum
  rw [mixed_upper_angular]
  change (∀ s t, mixedCorner p m i j s t z ≤ _) ↔
    cornerMaximum (massiveK p i j) (massiveB p m i j) (massiveC p m i j)
      (pairQ p i j z) (z (i, 0)) (z (j, 0)) ≤ _
  unfold cornerMaximum
  simp only [max_le_iff]
  have corner (s t : Bool) :
      mixedCorner p m i j s t z =
        massiveEnergy (massiveK p i j) (massiveB p m i j) (massiveC p m i j) (pairQ p i j z)
          (if s then z (i, 0) else -z (i, 0)) (if t then z (j, 0) else -z (j, 0)) := by
    cases s <;> cases t <;> simp [mixedCorner, radiusSign]
  simp only [corner]
  constructor
  · intro h
    exact ⟨⟨h false false, h false true⟩, h true false, h true true⟩
  · rintro ⟨⟨hff, hft⟩, htf, htt⟩ s t
    cases s <;> cases t <;> assumption

theorem mixed_lower_convex (p : ι → NominalParticle) (m : ι → ℝ) (i j : ι)
    (hi : 0 < (p i).q) (hj : 0 < (p j).q) :
    ConvexOn ℝ univ (mixedLowerLoss p m i j) := by
  have hk := (massive_coeff_signs p m i j hi hj).1
  have cx : ConvexOn ℝ univ (fun z : LogAllocation ι =>
      |(p i).x - (p j).x| • (Real.exp (z (i, 1)) + Real.exp (z (j, 1)))) :=
    ConvexOn.smul (abs_nonneg _) ((blend_coordinate (i, 1)).exp_convex.add (blend_coordinate (j, 1)).exp_convex)
  have cy : ConvexOn ℝ univ (fun z : LogAllocation ι =>
      |(p i).y - (p j).y| • (Real.exp (z (i, 2)) + Real.exp (z (j, 2)))) :=
    ConvexOn.smul (abs_nonneg _) ((blend_coordinate (i, 2)).exp_convex.add (blend_coordinate (j, 2)).exp_convex)
  have hh := ConvexOn.smul (show 0 ≤ 2 * massiveK p i j by positivity) (cx.add cy)
  have ha := ((blend_coordinate (i, 0)).add (blend_coordinate (j, 0))).mul_const
    (massiveK p i j * separation p i j + |massiveB p m i j - massiveC p m i j|)
  refine ⟨convex_univ, ?_⟩
  intro x hx y hy a b h₁ h₂ hab
  have hl := hh.2 hx hy h₁ h₂ hab
  have hlin := ha x y a b hab
  simp only [mixedLowerLoss, angularLoss, smul_eq_mul, Pi.add_apply] at hl hlin ⊢
  linarith only [hl, hlin]

theorem mixed_domain_convex : Convex ℝ (mixedDomain : Set (LogAllocation ι)) := by
  intro x hx y hy a b ha hb hab i
  change 0 < a * x (i, 0) + b * y (i, 0)
  rcases lt_or_eq_of_le ha with ha' | ha'
  · exact add_pos_of_pos_of_nonneg (mul_pos ha' (hx i)) (mul_nonneg hb (hy i).le)
  · have hb' : 0 < b := by linarith
    exact add_pos_of_nonneg_of_pos (mul_nonneg ha (hx i).le) (mul_pos hb' (hy i))

theorem mixed_improved_convex (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ)
    (i j : ι) (hi : 0 < (p i).q) (hj : 0 < (p j).q)
    (hε : 0 < 1 + ε) (h0 : 0 < massiveReference p m i j) :
    Convex ℝ {z ∈ mixedDomain | mixedImproved p m ε i j z} := by
  have heq : {z ∈ mixedDomain | mixedImproved p m ε i j z} =
      mixedDomain ∩ ((⋂ s, ⋂ t, {z | z ∈ univ ∧ mixedCornerLog p m ε i j s t z ≤ 0}) ∩
        {z | z ∈ univ ∧ mixedLowerLoss p m i j z ≤ ε * massiveReference p m i j}) := by
    ext z
    simp [mixedImproved, mixed_log_iff_corner p m ε i j _ _ z hi hj hε h0]
    tauto
  rw [heq]
  exact mixed_domain_convex.inter
    ((convex_iInter fun s => convex_iInter fun t => (mixed_corner_log_convex p m ε i j s t hi hj).convex_le 0).inter
      ((mixed_lower_convex p m i j hi hj).convex_le (ε * massiveReference p m i j)))

variable [Fintype ι]

def mixedObjective (z : LogAllocation ι) : ℝ :=
  ∑ i, (Real.log (z (i, 0)) + z (i, 1) + z (i, 2))

theorem mixed_objective_concave : ConcaveOn ℝ mixedDomain (mixedObjective : LogAllocation ι → ℝ) := by
  refine ⟨mixed_domain_convex, ?_⟩
  intro x hx y hy a b ha hb hab
  change a * (∑ i, _) + b * (∑ i, _) ≤ ∑ i, _
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  intro i _
  have hlog := strictConcaveOn_log_Ioi.concaveOn.2 (hx i) (hy i) ha hb hab
  change a * Real.log (x (i, 0)) + b * Real.log (y (i, 0)) ≤
    Real.log (a * x (i, 0) + b * y (i, 0)) at hlog
  change a * (Real.log (x (i, 0)) + x (i, 1) + x (i, 2)) +
      b * (Real.log (y (i, 0)) + y (i, 1) + y (i, 2)) ≤
    Real.log (a * x (i, 0) + b * y (i, 0)) + (a * x (i, 1) + b * y (i, 1)) +
      (a * x (i, 2) + b * y (i, 2))
  linarith

end
end PhysCompress
