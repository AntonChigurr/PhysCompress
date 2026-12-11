module

public import PhysCompress.MasslessExtrema
public import PhysCompress.Certificates

@[expose] public section

namespace PhysCompress

noncomputable section

def NullRobust (p t : ChartParticle) (ε : ℝ) : Prop :=
  ∀ e f : Perturbation, p.Admits e → t.Admits f →
    |nullPairSq p t e f - nullReference p t| ≤ ε * nullReference p t

def NullCriterion (p t : ChartParticle) (ε : ℝ) : Prop :=
  Real.exp (p.r + t.r) * angularUpper p t ≤ (1 + ε) * referenceAngular p t

theorem null_robust_iff (p t : ChartParticle) (ε : ℝ) (hp : p.Valid) (ht : t.Valid) :
    NullRobust p t ε ↔ NullCriterion p t ε := by
  have hk := mul_pos hp.1 ht.1
  have hscale : NullCriterion p t ε ↔
      nullMaximum p t ≤ (1 + ε) * nullReference p t := by
    unfold NullCriterion
    rw [nullMaximum, null_reference_formula, mul_assoc, mul_left_comm (1 + ε)]
    exact (mul_le_mul_iff_of_pos_left hk).symm
  rw [hscale]
  constructor
  · intro h
    obtain ⟨e, f, he, hf, hmax⟩ := null_attainment p t hp ht true
    have hh := h e f he hf
    change nullPairSq p t e f = nullMaximum p t at hmax
    rw [hmax] at hh
    linarith [(abs_le.mp hh).2]
  · intro h e f he hf
    obtain ⟨hl, hu⟩ := null_bounds p t hp ht e f he hf
    exact abs_le.mpr ⟨by linarith [null_error_dominance p t hp ht], by linarith⟩

theorem null_zero_reference_iff (p t : ChartParticle) (ε : ℝ)
    (hp : p.Valid) (ht : t.Valid) (hD : referenceAngular p t = 0) :
    NullRobust p t ε ↔ p.a = 0 ∧ t.a = 0 ∧ p.b = 0 ∧ t.b = 0 := by
  have hd : (p.x - t.x) ^ 2 + (p.y - t.y) ^ 2 = 0 := by
    simpa [referenceAngular, angularSq, unchanged] using hD
  have hx : p.x - t.x = 0 := by nlinarith [sq_nonneg (p.y - t.y)]
  have hy : p.y - t.y = 0 := by nlinarith [sq_nonneg (p.x - t.x)]
  rw [null_robust_iff p t ε hp ht]
  unfold NullCriterion angularUpper
  rw [hD, mul_zero, hx, hy, abs_zero, zero_add, zero_add]
  constructor
  · intro h
    have hs : (p.a + t.a) ^ 2 + (p.b + t.b) ^ 2 ≤ 0 :=
      nonpos_of_mul_nonpos_right h (Real.exp_pos _)
    have ha : p.a + t.a = 0 := by nlinarith [sq_nonneg (p.b + t.b)]
    have hb : p.b + t.b = 0 := by nlinarith [sq_nonneg (p.a + t.a)]
    exact ⟨by linarith [hp.2.2.1, ht.2.2.1], by linarith [hp.2.2.1, ht.2.2.1],
      by linarith [hp.2.2.2, ht.2.2.2], by linarith [hp.2.2.2, ht.2.2.2]⟩
  · rintro ⟨ha, ha', hb, hb'⟩
    simp [ha, ha', hb, hb']

variable {ι : Type*}

def GlobalAdmissible (u : Finset ι) (p : ι → ChartParticle) (e : ι → Perturbation) : Prop :=
  ∀ i ∈ u, (p i).Admits (e i)

def EventRobust (u : Finset ι) (p : ι → ChartParticle) (ε : ℝ) : Prop :=
  ∀ e : ι → Perturbation, GlobalAdmissible u p e →
    ∀ s ⊆ u, |invariantMassSq s (fun i => reconstructNull (p i) (e i)) -
      invariantMassSq s (fun i => reconstructNull (p i) unchanged)| ≤
      ε * invariantMassSq s (fun i => reconstructNull (p i) unchanged)

theorem extend_pair_perturbation [DecidableEq ι] (u : Finset ι) (p : ι → ChartParticle)
    (hp : ∀ i ∈ u, (p i).Valid) (i j : ι) (hij : i ≠ j) (e f : Perturbation)
    (he : (p i).Admits e) (hf : (p j).Admits f) :
    ∃ g : ι → Perturbation, GlobalAdmissible u p g ∧ g i = e ∧ g j = f ∧
      ∀ k, k ≠ i → k ≠ j → g k = unchanged := by
  let g := fun k => if k = i then e else if k = j then f else unchanged
  refine ⟨g, ?_, by simp [g], by simp [g, hij.symm], ?_⟩
  · intro k hk
    by_cases hki : k = i
    · subst k; simpa [g] using he
    · by_cases hkj : k = j
      · subst k; simpa [g, hki] using hf
      · simpa [g, hki, hkj] using unchanged_admissible (p k) (hp k hk)
  · intro k hki hkj
    simp [g, hki, hkj]

theorem null_pair_bound_iff_gram (p t : ChartParticle) (e f : Perturbation) (ε : ℝ) :
    (|nullPairSq p t e f - nullReference p t| ≤ ε * nullReference p t) ↔
      (|minkowski (reconstructNull p e) (reconstructNull t f) -
        minkowski (reconstructNull p unchanged) (reconstructNull t unchanged)| ≤
        ε * minkowski (reconstructNull p unchanged) (reconstructNull t unchanged)) := by
  unfold nullReference nullPairSq
  rw [← mul_sub, abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 2)]
  constructor <;> intro h <;> linarith

theorem event_robust_iff [DecidableEq ι] (u : Finset ι) (p : ι → ChartParticle) (ε : ℝ)
    (hp : ∀ i ∈ u, (p i).Valid) :
    EventRobust u p ε ↔ ∀ i ∈ u, ∀ j ∈ u, i ≠ j → NullCriterion (p i) (p j) ε := by
  have shell (e : Perturbation) (i : ι) :
      minkowski (reconstructNull (p i) e) (reconstructNull (p i) e) = 0 :=
    massless_shell _ _ _
  constructor
  · intro h i hi j hj hij
    apply (null_robust_iff (p i) (p j) ε (hp i hi) (hp j hj)).mp
    intro e f he hf
    obtain ⟨g, hg, hgi, hgj, _⟩ := extend_pair_perturbation u p hp i j hij e f he hf
    have hh := (massless_pair_constraints_iff u (fun k => reconstructNull (p k) unchanged)
      (fun k => reconstructNull (p k) (g k)) ε (fun k _ => shell unchanged k)
      (fun k _ => shell (g k) k)).mpr (h g hg) i hi j hj hij
    exact (null_pair_bound_iff_gram (p i) (p j) e f ε).mpr (by simpa [hgi, hgj] using hh)
  · intro h g hg
    apply (massless_pair_constraints_iff u (fun k => reconstructNull (p k) unchanged)
      (fun k => reconstructNull (p k) (g k)) ε (fun k _ => shell unchanged k)
      (fun k _ => shell (g k) k)).mp
    intro i hi j hj hij
    exact (null_pair_bound_iff_gram (p i) (p j) (g i) (g j) ε).mp
      ((null_robust_iff (p i) (p j) ε (hp i hi) (hp j hj)).mpr (h i hi j hj hij)
        (g i) (g j) (hg i hi) (hg j hj))

end
end PhysCompress
