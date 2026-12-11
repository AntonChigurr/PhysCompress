module

public import Mathlib.Tactic

@[expose] public section

namespace PhysCompress

noncomputable section

structure FourMomentum where
  e : ℝ
  px : ℝ
  py : ℝ
  pz : ℝ

def minkowski (p r : FourMomentum) : ℝ :=
  p.e * r.e - p.px * r.px - p.py * r.py - p.pz * r.pz

def FutureCausal (p : FourMomentum) : Prop :=
  0 ≤ p.e ∧ 0 ≤ minkowski p p

/-- Light-cone chart with `q = E + pz`, transverse slopes `x, y` and mass parameter `m`. -/
def momentum (q x y m : ℝ) : FourMomentum :=
  let k := q * (x ^ 2 + y ^ 2) + m ^ 2 / q
  ⟨(q + k) / 2, q * x, q * y, (q - k) / 2⟩

def massless (q x y : ℝ) : FourMomentum := momentum q x y 0

def boundaryRay (e : ℝ) : FourMomentum := ⟨e, 0, 0, -e⟩

theorem minkowski_signature (p : FourMomentum) :
    minkowski p p = p.e ^ 2 - p.px ^ 2 - p.py ^ 2 - p.pz ^ 2 := by
  unfold minkowski
  ring

theorem lightCone_coordinates (q x y m : ℝ) :
    (momentum q x y m).e + (momentum q x y m).pz = q ∧
    (momentum q x y m).e - (momentum q x y m).pz =
      q * (x ^ 2 + y ^ 2) + m ^ 2 / q ∧
    (momentum q x y m).px = q * x ∧ (momentum q x y m).py = q * y := by
  unfold momentum
  refine ⟨?_, ?_, rfl, rfl⟩ <;> ring

theorem mass_shell (q x y m : ℝ) (hq : q ≠ 0) :
    minkowski (momentum q x y m) (momentum q x y m) = m ^ 2 := by
  unfold minkowski momentum
  dsimp
  field_simp
  ring

theorem massless_shell (q x y : ℝ) : minkowski (massless q x y) (massless q x y) = 0 := by
  by_cases hq : q = 0
  · subst q
    norm_num [minkowski, massless, momentum]
  · simpa [massless] using mass_shell q x y 0 hq

theorem exact_mass_preservation (q x y q' x' y' m : ℝ) (hq : q ≠ 0) (hq' : q' ≠ 0) :
    minkowski (momentum q' x' y' m) (momentum q' x' y' m) =
      minkowski (momentum q x y m) (momentum q x y m) := by
  rw [mass_shell _ _ _ _ hq', mass_shell _ _ _ _ hq]

theorem momentum_futureCausal (q x y m : ℝ) (hq : 0 < q) :
    FutureCausal (momentum q x y m) := by
  refine ⟨?_, mass_shell q x y m hq.ne' ▸ sq_nonneg m⟩
  exact div_nonneg (add_nonneg hq.le
    (add_nonneg (mul_nonneg hq.le (add_nonneg (sq_nonneg x) (sq_nonneg y)))
      (div_nonneg (sq_nonneg m) hq.le))) (by norm_num)

theorem lightCone_inverse (p : FourMomentum) (m : ℝ)
    (hq : p.e + p.pz ≠ 0) (hs : minkowski p p = m ^ 2) :
    momentum (p.e + p.pz) (p.px / (p.e + p.pz)) (p.py / (p.e + p.pz)) m = p := by
  have hk : (p.e + p.pz) *
      ((p.px / (p.e + p.pz)) ^ 2 + (p.py / (p.e + p.pz)) ^ 2) +
      m ^ 2 / (p.e + p.pz) = p.e - p.pz := by
    have hh := (div_eq_iff hq).2 (show p.px ^ 2 + p.py ^ 2 + m ^ 2 =
        (p.e - p.pz) * (p.e + p.pz) by rw [minkowski_signature] at hs; linarith [show
          (p.e - p.pz) * (p.e + p.pz) = p.e ^ 2 - p.pz ^ 2 by ring])
    rw [← hh]
    field_simp
  cases p with
  | mk e px py pz =>
    dsimp at hq hk ⊢
    unfold momentum
    dsimp
    rw [hk]
    congr 1
    · ring
    · rw [mul_comm, div_mul_cancel₀ _ hq]
    · rw [mul_comm, div_mul_cancel₀ _ hq]
    · ring

theorem future_shell_parametrization (p : FourMomentum) (m : ℝ)
    (he : 0 ≤ p.e) (hs : minkowski p p = m ^ 2) :
    (0 < p.e + p.pz ∧
      p = momentum (p.e + p.pz) (p.px / (p.e + p.pz)) (p.py / (p.e + p.pz)) m) ∨
    (m = 0 ∧ p = boundaryRay p.e) := by
  have h := minkowski_signature p
  have hz : 0 ≤ p.e + p.pz := by
    by_contra! hn
    have hp := mul_pos (sub_pos.mpr (show p.pz < p.e by linarith))
      (neg_pos.mpr hn)
    nlinarith only [h, hs, hp, sq_nonneg p.px, sq_nonneg p.py, sq_nonneg m]
  rcases hz.eq_or_lt with hz | hz
  · right
    have hh : p.px ^ 2 + p.py ^ 2 + m ^ 2 = 0 := by
      have hpz : p.pz = -p.e := by linarith
      rw [hpz] at h
      nlinarith only [h, hs]
    have hm : m = 0 := by nlinarith only [hh, sq_nonneg p.px, sq_nonneg p.py]
    have hx : p.px = 0 := by nlinarith only [hh, sq_nonneg m, sq_nonneg p.py]
    have hy : p.py = 0 := by nlinarith only [hh, sq_nonneg m, sq_nonneg p.px]
    refine ⟨hm, ?_⟩
    cases p
    unfold boundaryRay
    congr 1
    linarith
  · exact Or.inl ⟨hz, (lightCone_inverse p m hz.ne' hs).symm⟩

theorem boundaryRay_future_massless (e : ℝ) (he : 0 ≤ e) :
    FutureCausal (boundaryRay e) ∧ minkowski (boundaryRay e) (boundaryRay e) = 0 := by
  have h : minkowski (boundaryRay e) (boundaryRay e) = 0 := by
    unfold minkowski boundaryRay
    ring
  exact ⟨⟨he, h.ge⟩, h⟩

theorem minkowski_nonneg (p r : FourMomentum) (hp : FutureCausal p) (hr : FutureCausal r) :
    0 ≤ minkowski p r := by
  let a := p.px ^ 2 + p.py ^ 2 + p.pz ^ 2
  let b := r.px ^ 2 + r.py ^ 2 + r.pz ^ 2
  let d := p.px * r.px + p.py * r.py + p.pz * r.pz
  have ha : a ≤ p.e ^ 2 := by
    have h := hp.2
    rw [minkowski_signature] at h
    dsimp [a]
    linarith
  have hb : b ≤ r.e ^ 2 := by
    have h := hr.2
    rw [minkowski_signature] at h
    dsimp [b]
    linarith
  have hb0 : 0 ≤ b := by dsimp [b]; positivity
  have hd : d ^ 2 ≤ a * b := by
    dsimp [d, a, b]
    nlinarith only [sq_nonneg (p.px * r.py - p.py * r.px),
      sq_nonneg (p.px * r.pz - p.pz * r.px), sq_nonneg (p.py * r.pz - p.pz * r.py)]
  have hab : a * b ≤ p.e ^ 2 * r.e ^ 2 :=
    mul_le_mul ha hb hb0 (sq_nonneg p.e)
  have he : 0 ≤ p.e * r.e := mul_nonneg hp.1 hr.1
  by_contra! hn
  have hlt : p.e * r.e < d := by unfold minkowski at hn; dsimp [d]; linarith
  have hh := mul_pos (sub_pos.mpr hlt) (add_pos_of_pos_of_nonneg (he.trans_lt hlt) he)
  nlinarith only [hh, hd, hab]

theorem massive_pair_identity (qi qj xi xj yi yj mi mj : ℝ)
    (hi : qi ≠ 0) (hj : qj ≠ 0) :
    2 * minkowski (momentum qi xi yi mi) (momentum qj xj yj mj) =
      qi * qj * ((xi - xj) ^ 2 + (yi - yj) ^ 2) +
        (qj / qi) * mi ^ 2 + (qi / qj) * mj ^ 2 := by
  unfold minkowski momentum
  dsimp
  field_simp
  ring

theorem massless_pair_identity (qi qj xi xj yi yj : ℝ) :
    2 * minkowski (massless qi xi yi) (massless qj xj yj) =
      qi * qj * ((xi - xj) ^ 2 + (yi - yj) ^ 2) := by
  unfold minkowski massless momentum
  dsimp
  simp only [zero_pow (by decide : (2 : ℕ) ≠ 0), zero_div, add_zero]
  ring

end

end PhysCompress
