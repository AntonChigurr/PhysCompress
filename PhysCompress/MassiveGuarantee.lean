module

public import PhysCompress.MassiveConvexity

@[expose] public section

namespace PhysCompress

noncomputable section

variable {ι : Type*}

theorem square_angular_loss (d A : ℝ) (hd : 0 ≤ d) :
    d ^ 2 - 2 * d * A ≤ (max 0 (d - A)) ^ 2 := by
  by_cases h : A ≤ d
  · rw [max_eq_right (sub_nonneg.mpr h)]
    nlinarith only [sq_nonneg A]
  · have hm := mul_nonneg hd (sub_nonneg.mpr (le_of_not_ge h))
    nlinarith only [hm, sq_nonneg d, sq_nonneg (max 0 (d - A))]

theorem mixed_angular_loss_bound (p : ι → NominalParticle) (i j : ι)
    (z : LogAllocation ι) (e f : Perturbation) (hK : 0 ≤ massiveK p i j)
    (he : (allocateMixed p z i).Admits e) (hf : (allocateMixed p z j).Admits f) :
    massiveK p i j * separation p i j - angularLoss p i j z ≤
      massiveK p i j * angularSq (allocateMixed p z i) (allocateMixed p z j) e f := by
  have hx := square_angular_loss (|(p i).x - (p j).x|)
    (Real.exp (z (i, 1)) + Real.exp (z (j, 1))) (abs_nonneg _)
  have hy := square_angular_loss (|(p i).y - (p j).y|)
    (Real.exp (z (i, 2)) + Real.exp (z (j, 2))) (abs_nonneg _)
  have h := mul_le_mul_of_nonneg_left ((add_le_add hx hy).trans
    (angular_bounds _ _ _ _ he hf).1) hK
  unfold angularLoss separation
  linarith only [h]

theorem lower_massive_energy_estimate (K B C D H d R u v : ℝ)
    (hK : 0 ≤ K) (hB : 0 ≤ B) (hC : 0 ≤ C) (hD : 0 ≤ D) (hH : 0 ≤ H) (hd : 0 ≤ d)
    (hR : 0 ≤ R) (hsum : -R ≤ u + v) (hdiff : |v - u| ≤ R)
    (hang : K * D - H ≤ K * d) :
    K * D + B + C - (H + (K * D + |B - C|) * R) ≤ massiveEnergy K B C d u v := by
  have h₁ := mul_le_mul_of_nonneg_right (Real.exp_le_exp.mpr hsum) (mul_nonneg hK hd)
  have h₂ := mul_le_mul_of_nonneg_left hang (Real.exp_pos (-R)).le
  have h₃ := mul_le_mul_of_nonneg_right (Real.add_one_le_exp (-R)) (mul_nonneg hK hD)
  have hz : Real.exp (-R) ≤ 1 := by simpa using Real.exp_le_exp.mpr (neg_nonpos.mpr hR)
  have h₄ := mul_le_mul_of_nonneg_right hz hH
  have h₅ := mul_le_mul_of_nonneg_left (Real.add_one_le_exp (v - u)) hB
  have h₆ := mul_le_mul_of_nonneg_left (Real.add_one_le_exp (u - v)) hC
  have h₇ := (abs_le.mp ((abs_mul (B - C) (v - u)).symm ▸
    (mul_le_mul_of_nonneg_left hdiff (abs_nonneg (B - C))))).1
  unfold massiveEnergy
  linarith only [h₁, h₂, h₃, h₄, h₅, h₆, h₇]

theorem mixed_lower_guarantee (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ)
    (i j : ι) (z : LogAllocation ι) (e f : Perturbation)
    (hi : 0 < (p i).q) (hj : 0 < (p j).q)
    (he : (allocateMixed p z i).Admits e) (hf : (allocateMixed p z j).Admits f)
    (hl : mixedLowerLoss p m i j z ≤ ε * massiveReference p m i j) :
    massiveReference p m i j -
      massivePairSq (allocateMixed p z i) (allocateMixed p z j) (m i) (m j) e f ≤
        ε * massiveReference p m i j := by
  have ⟨hK, hB, hC⟩ := massive_coeff_signs p m i j hi hj
  have hu : |e.energy| ≤ z (i, 0) := he.1
  have hv : |f.energy| ≤ z (j, 0) := hf.1
  rw [massive_pair_formula _ _ _ _ _ _ hi hj]
  have h := lower_massive_energy_estimate (massiveK p i j) (massiveB p m i j) (massiveC p m i j)
    (separation p i j) (angularLoss p i j z)
    (angularSq (allocateMixed p z i) (allocateMixed p z j) e f) (z (i, 0) + z (j, 0))
    e.energy f.energy hK.le hB hC
    (by unfold separation; positivity) (by unfold angularLoss; positivity) (by unfold angularSq; positivity)
    (add_nonneg ((abs_nonneg _).trans hu) ((abs_nonneg _).trans hv))
    (by linarith [(abs_le.mp hu).1, (abs_le.mp hv).1])
    ((abs_sub _ _).trans (by linarith))
    (mixed_angular_loss_bound p i j z e f hK.le he hf)
  unfold massiveReference mixedLowerLoss at hl
  unfold massiveReference
  change _ - massiveEnergy (massiveK p i j) (massiveB p m i j) (massiveC p m i j) _ _ _ ≤ _
  linarith only [h, hl]

theorem mixed_old_implies_improved (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ)
    (i j : ι) (z : LogAllocation ι) (hi : 0 < (p i).q) (hj : 0 < (p j).q)
    (hri : 0 ≤ z (i, 0)) (hrj : 0 ≤ z (j, 0)) (hold : mixedOld p m ε i j z) :
    mixedImproved p m ε i j z := by
  have ⟨hK, hB, hC⟩ := massive_coeff_signs p m i j hi hj
  let R := z (i, 0) + z (j, 0)
  have hR : 0 ≤ R := add_nonneg hri hrj
  have hQ := pairQ_pos p i j z
  unfold mixedOld at hold
  constructor
  · intro s t
    have hu : |radiusSign s * z (i, 0)| ≤ z (i, 0) := by
      cases s <;> simp [radiusSign, abs_of_nonneg hri]
    have hv : |radiusSign t * z (j, 0)| ≤ z (j, 0) := by
      cases t <;> simp [radiusSign, abs_of_nonneg hrj]
    have hs := abs_le.mp hu
    have ht := abs_le.mp hv
    have h₁ := mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left
      (Real.exp_le_exp.mpr (add_le_add hs.2 ht.2)) hK.le) hQ.le
    have h₂ := mul_le_mul_of_nonneg_left
      (Real.exp_le_exp.mpr (show radiusSign t * z (j, 0) - radiusSign s * z (i, 0) ≤ R by
        dsimp [R]; linarith [hs.1, ht.2])) hB
    have h₃ := mul_le_mul_of_nonneg_left
      (Real.exp_le_exp.mpr (show radiusSign s * z (i, 0) - radiusSign t * z (j, 0) ≤ R by
        dsimp [R]; linarith [ht.1, hs.2])) hC
    unfold mixedCorner massiveEnergy
    change _ ≤ _ at hold
    dsimp [R] at h₂ h₃
    linarith only [h₁, h₂, h₃, hold]
  · have hbase : 0 ≤ massiveReference p m i j := by unfold massiveReference separation; positivity
    have hH : 0 ≤ angularLoss p i j z := by unfold angularLoss; positivity
    have hU : massiveReference p m i j + angularLoss p i j z ≤
        massiveK p i j * pairQ p i j z + massiveB p m i j + massiveC p m i j := by
      have hx := mul_nonneg hK.le (sq_nonneg (Real.exp (z (i, 1)) + Real.exp (z (j, 1))))
      have hy := mul_nonneg hK.le (sq_nonneg (Real.exp (z (i, 2)) + Real.exp (z (j, 2))))
      unfold massiveReference separation angularLoss pairQ angularPolynomial
      linarith only [hx, hy]
    have hE : 1 ≤ Real.exp R := by simpa using Real.exp_le_exp.mpr hR
    have hb := mul_le_mul_of_nonneg_right (Real.add_one_le_exp R) hbase
    have hh := mul_le_mul_of_nonneg_right hE hH
    have ht := mul_le_mul_of_nonneg_left hU (Real.exp_pos R).le
    have ha := abs_sub (massiveB p m i j) (massiveC p m i j)
    rw [abs_of_nonneg hB, abs_of_nonneg hC] at ha
    have hm := mul_le_mul_of_nonneg_right (add_le_add_left ha (massiveK p i j * separation p i j)) hR
    change Real.exp R * _ ≤ _ at hold
    unfold mixedLowerLoss
    change angularLoss p i j z + _ * R ≤ _
    unfold massiveReference at hb ht hold ⊢
    linarith only [hb, hh, ht, hm, hold]

theorem mixed_upper_physical_iff (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ)
    (i j : ι) (z : LogAllocation ι) (hi : 0 < (p i).q) (hj : 0 < (p j).q)
    (hr : z ∈ mixedDomain) (hε : 0 < 1 + ε) (h0 : 0 < massiveReference p m i j) :
    (∀ s t, mixedCornerLog p m ε i j s t z ≤ 0) ↔
      ∀ e f, (allocateMixed p z i).Admits e → (allocateMixed p z j).Admits f →
        massivePairSq (allocateMixed p z i) (allocateMixed p z j) (m i) (m j) e f ≤
          (1 + ε) * massiveReference p m i j := by
  have valid (k : ι) (hq : 0 < (p k).q) : (allocateMixed p z k).Valid :=
    ⟨hq, (hr k).le, (Real.exp_pos _).le, (Real.exp_pos _).le⟩
  have h := massive_physical_extrema _ _ (m i) (m j) (valid i hi) (valid j hj)
  rw [mixed_corners_exact p m ε i j z hi hj hε h0]
  constructor
  · intro hm e f he hf
    exact (h.1 e f he hf).2.trans hm
  · intro hu
    obtain ⟨e, f, he, hf, _, _, hv⟩ := h.2.1
    rw [← hv]
    exact hu e f he hf

theorem mixed_improved_physical (p : ι → NominalParticle) (m : ι → ℝ) (ε : ℝ)
    (i j : ι) (z : LogAllocation ι) (hi : 0 < (p i).q) (hj : 0 < (p j).q)
    (hr : z ∈ mixedDomain) (hε : 0 < 1 + ε) (h0 : 0 < massiveReference p m i j)
    (h : mixedImproved p m ε i j z) (e f : Perturbation)
    (he : (allocateMixed p z i).Admits e) (hf : (allocateMixed p z j).Admits f) :
    |massivePairSq (allocateMixed p z i) (allocateMixed p z j) (m i) (m j) e f -
      massiveReference p m i j| ≤ ε * massiveReference p m i j := by
  have hl := mixed_lower_guarantee p m ε i j z e f hi hj he hf h.2
  have hu := (mixed_upper_physical_iff p m ε i j z hi hj hr hε h0).mp
    (fun s t => (mixed_log_iff_corner p m ε i j s t z hi hj hε h0).mpr (h.1 s t)) e f he hf
  exact abs_le.mpr ⟨by linarith only [hl], by linarith only [hu]⟩

end
end PhysCompress
