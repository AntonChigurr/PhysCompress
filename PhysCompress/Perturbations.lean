module

public import PhysCompress.ExactScalarExtrema
public import Mathlib.Analysis.SpecialFunctions.Exp
public import Mathlib.Analysis.SpecialFunctions.Log.Basic

@[expose] public section

namespace PhysCompress

noncomputable section

structure ChartParticle where
  q : ℝ
  x : ℝ
  y : ℝ
  r : ℝ
  a : ℝ
  b : ℝ

structure Perturbation where
  energy : ℝ
  x : ℝ
  y : ℝ

def ChartParticle.Valid (p : ChartParticle) : Prop :=
  0 < p.q ∧ 0 ≤ p.r ∧ 0 ≤ p.a ∧ 0 ≤ p.b

def ChartParticle.Admits (p : ChartParticle) (e : Perturbation) : Prop :=
  |e.energy| ≤ p.r ∧ |e.x| ≤ p.a ∧ |e.y| ≤ p.b

def unchanged : Perturbation := ⟨0, 0, 0⟩

def reconstruct (p : ChartParticle) (e : Perturbation) (m : ℝ) : FourMomentum :=
  momentum (p.q * Real.exp e.energy) (p.x + e.x) (p.y + e.y) m

def reconstructNull (p : ChartParticle) (e : Perturbation) : FourMomentum :=
  massless (p.q * Real.exp e.energy) (p.x + e.x) (p.y + e.y)

def angularSq (p t : ChartParticle) (e f : Perturbation) : ℝ :=
  (p.x + e.x - (t.x + f.x)) ^ 2 + (p.y + e.y - (t.y + f.y)) ^ 2

def referenceAngular (p t : ChartParticle) : ℝ := angularSq p t unchanged unchanged

def angularLower (p t : ChartParticle) : ℝ :=
  (max 0 (|p.x - t.x| - (p.a + t.a))) ^ 2 +
    (max 0 (|p.y - t.y| - (p.b + t.b))) ^ 2

def angularUpper (p t : ChartParticle) : ℝ :=
  (|p.x - t.x| + (p.a + t.a)) ^ 2 + (|p.y - t.y| + (p.b + t.b)) ^ 2

theorem unchanged_admissible (p : ChartParticle) (hp : p.Valid) : p.Admits unchanged := by
  simpa [ChartParticle.Admits, unchanged] using And.intro hp.2.1 (And.intro hp.2.2.1 hp.2.2.2)

theorem reconstruct_null_unchanged (p : ChartParticle) :
    reconstructNull p unchanged = massless p.q p.x p.y := by
  simp [reconstructNull, unchanged]

theorem reconstruct_physical (p : ChartParticle) (hp : p.Valid) (e : Perturbation) (m : ℝ) :
    FutureCausal (reconstruct p e m) ∧ minkowski (reconstruct p e m) (reconstruct p e m) = m ^ 2 := by
  have hq := mul_pos hp.1 (Real.exp_pos e.energy)
  exact ⟨momentum_futureCausal _ _ _ _ hq, mass_shell _ _ _ _ hq.ne'⟩

theorem reference_angular_formula (p t : ChartParticle) :
    referenceAngular p t = |p.x - t.x| ^ 2 + |p.y - t.y| ^ 2 := by
  simp [referenceAngular, angularSq, unchanged, sq_abs]

theorem angular_bounds (p t : ChartParticle) (e f : Perturbation)
    (he : p.Admits e) (hf : t.Admits f) :
    angularLower p t ≤ angularSq p t e f ∧ angularSq p t e f ≤ angularUpper p t := by
  have hx := square_interval_bounds (p.x - t.x) (p.a + t.a) (e.x - f.x)
    ((abs_sub _ _).trans (add_le_add he.2.1 hf.2.1))
  have hy := square_interval_bounds (p.y - t.y) (p.b + t.b) (e.y - f.y)
    ((abs_sub _ _).trans (add_le_add he.2.2 hf.2.2))
  simpa only [angularLower, angularUpper, angularSq, show p.x - t.x + (e.x - f.x) =
    p.x + e.x - (t.x + f.x) by ring, show p.y - t.y + (e.y - f.y) =
    p.y + e.y - (t.y + f.y) by ring] using
    And.intro (add_le_add hx.1 hy.1) (add_le_add hx.2 hy.2)

theorem angular_attainment (p t : ChartParticle) (hp : p.Valid) (ht : t.Valid)
    (u v : ℝ) (hu : |u| ≤ p.r) (hv : |v| ≤ t.r) (upper : Bool) :
    ∃ e f : Perturbation, p.Admits e ∧ t.Admits f ∧ e.energy = u ∧ f.energy = v ∧
      angularSq p t e f = if upper then angularUpper p t else angularLower p t := by
  have getError (d h : ℝ) (hh : 0 ≤ h) :
      ∃ k : ℝ, |k| ≤ h ∧ (d + k) ^ 2 =
        if upper then (|d| + h) ^ 2 else (max 0 (|d| - h)) ^ 2 := by
    cases upper
    · exact square_interval_min d h hh
    · exact square_interval_max d h hh
  obtain ⟨x, hx, hxe⟩ := getError (p.x - t.x) (p.a + t.a) (add_nonneg hp.2.2.1 ht.2.2.1)
  obtain ⟨y, hy, hye⟩ := getError (p.y - t.y) (p.b + t.b) (add_nonneg hp.2.2.2 ht.2.2.2)
  obtain ⟨ex, fx, hex, hfx, hxs⟩ := (interval_difference p.a t.a x hp.2.2.1 ht.2.2.1).mpr hx
  obtain ⟨ey, fy, hey, hfy, hys⟩ := (interval_difference p.b t.b y hp.2.2.2 ht.2.2.2).mpr hy
  refine ⟨⟨u, ex, ey⟩, ⟨v, fx, fy⟩, ⟨hu, hex, hey⟩, ⟨hv, hfx, hfy⟩, rfl, rfl, ?_⟩
  change (p.x + ex - (t.x + fx)) ^ 2 + (p.y + ey - (t.y + fy)) ^ 2 = _
  rw [show p.x + ex - (t.x + fx) = p.x - t.x + x by linarith,
      show p.y + ey - (t.y + fy) = p.y - t.y + y by linarith, hxe, hye]
  cases upper <;> rfl

theorem angular_dominance (p t : ChartParticle) :
    2 * referenceAngular p t ≤ angularUpper p t + angularLower p t := by
  have hx := square_extrema_dominance (p.x - t.x) (p.a + t.a)
  have hy := square_extrema_dominance (p.y - t.y) (p.b + t.b)
  unfold referenceAngular angularSq unchanged angularUpper angularLower
  dsimp
  rw [add_zero, add_zero, add_zero, add_zero]
  linarith

theorem angular_order (p t : ChartParticle) (hp : p.Valid) (ht : t.Valid) :
    0 ≤ angularLower p t ∧ angularLower p t ≤ angularUpper p t := by
  have h := angular_bounds p t unchanged unchanged (unchanged_admissible p hp) (unchanged_admissible t ht)
  exact ⟨by unfold angularLower; positivity, h.1.trans h.2⟩

end
end PhysCompress
