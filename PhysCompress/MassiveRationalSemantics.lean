module

public import PhysCompress.MassiveTreeCertificate

@[expose] public section

namespace PhysCompress.RationalModel

noncomputable section

/-- All finite encodings, including subnormals and both signed zeros. -/
structure Finite64 where
  sign : Bool
  exponent : Fin 2047
  fraction : Fin (2^52)

def Finite64.value (b : Finite64) : ℚ :=
  (if b.sign then -1 else 1) *
    (if b.exponent.val = 0 then (b.fraction.val : ℚ) / 2^1074
     else (2^52 + (b.fraction.val : ℚ)) * (2:ℚ) ^ b.exponent.val / 2^1075)

structure Canonical where
  q : ℚ
  x : ℚ
  y : ℚ
  μ : ℚ
  hq : 0 < q
  hμ : 0 ≤ μ

def fromBits (q x y μ : Finite64) (hq : 0 < q.value) (hm : 0 ≤ μ.value) : Canonical :=
  ⟨q.value, x.value, y.value, μ.value, hq, hm⟩

def Canonical.real (a : Canonical) := muMomentum a.q a.x a.y a.μ

def Canonical.cartesian (a : Canonical) : ℚ × ℚ × ℚ × ℚ :=
  (a.q*(1+a.x^2+a.y^2)/2+a.μ/(2*a.q), a.q*a.x, a.q*a.y,
   a.q*(1-a.x^2-a.y^2)/2-a.μ/(2*a.q))

theorem cartesian_exact (a : Canonical) :
    a.real = ⟨a.cartesian.1,a.cartesian.2.1,a.cartesian.2.2.1,a.cartesian.2.2.2⟩ := by
  simp [Canonical.real, Canonical.cartesian, muMomentum]

def Canonical.cross (a b : Canonical) : ℚ :=
  a.q*b.q*((a.x-b.x)^2+(a.y-b.y)^2) + a.μ*b.q/a.q + b.μ*a.q/b.q

theorem cross_exact (a b : Canonical) :
    (a.cross b : ℝ) = 2 * minkowski a.real b.real := by
  have ha : 0 < (a.q : ℝ) := by exact_mod_cast a.hq
  have hb : 0 < (b.q : ℝ) := by exact_mod_cast b.hq
  rw [Canonical.real, Canonical.real, mu_cross ha hb]
  simp [Canonical.cross]

theorem compare_exact (a b c d : Canonical) (ε : ℚ) :
    |c.cross d - a.cross b| ≤ ε * a.cross b ↔
    |2 * minkowski c.real d.real - 2 * minkowski a.real b.real| ≤
      (ε : ℝ) * (2 * minkowski a.real b.real) := by
  rw [← cross_exact, ← cross_exact]
  norm_cast

variable {I : Type*} [DecidableEq I]

def subset (s : Finset I) (a : I → Canonical) : ℚ :=
  (∑ i ∈ s, (a i).μ) + ∑ ij ∈ crossPairs s, (a ij.1).cross (a ij.2) / 2

theorem subset_exact (s : Finset I) (a : I → Canonical) :
    (subset s a : ℝ) = invariantMassSq s (fun i => (a i).real) := by
  rw [invariantMassSq_expansion]
  simp only [subset, Rat.cast_add, Rat.cast_sum, Rat.cast_div, Rat.cast_ofNat, cross_exact]
  congr 1
  · apply Finset.sum_congr rfl
    intro i _
    exact (mu_shell (by exact_mod_cast (a i).hq : 0 < ((a i).q : ℝ)) _ _ _).symm
  · apply Finset.sum_congr rfl
    intro ij _
    unfold gram
    ring

end
end PhysCompress.RationalModel
