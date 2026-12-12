module

public import PhysCompress.Certificates

@[expose] public section

namespace PhysCompress

noncomputable section

/-- The fourth coordinate is the squared mass. -/
def muMomentum (q x y μ : ℝ) : FourMomentum :=
  ⟨q * (1 + x^2 + y^2) / 2 + μ / (2*q), q*x, q*y,
   q * (1 - x^2 - y^2) / 2 - μ / (2*q)⟩

theorem mu_agrees (q x y m : ℝ) : muMomentum q x y (m^2) = momentum q x y m := by
  unfold muMomentum momentum
  rw [div_mul_eq_div_div_swap]
  congr 1 <;> ring

theorem mu_null (q x y : ℝ) : muMomentum q x y 0 = massless q x y := by
  simpa [massless] using mu_agrees q x y 0

theorem mu_shell {q : ℝ} (hq : 0 < q) (x y μ : ℝ) :
    minkowski (muMomentum q x y μ) (muMomentum q x y μ) = μ := by
  unfold minkowski muMomentum
  dsimp
  field_simp
  ring

theorem mu_energy {q μ : ℝ} (hq : 0 < q) (hμ : 0 ≤ μ) (x y : ℝ) :
    0 < (muMomentum q x y μ).e := by
  dsimp [muMomentum]
  positivity

theorem mu_future {q μ : ℝ} (hq : 0 < q) (hμ : 0 ≤ μ) (x y : ℝ) :
    FutureCausal (muMomentum q x y μ) :=
  ⟨(mu_energy hq hμ x y).le, hμ.trans (mu_shell hq x y μ).ge⟩

theorem mu_inverse (p : FourMomentum) (hp : FutureCausal p) (hq : 0 < p.e + p.pz) :
    muMomentum (p.e+p.pz) (p.px/(p.e+p.pz)) (p.py/(p.e+p.pz)) (minkowski p p) = p := by
  have h := Real.sq_sqrt hp.2
  rw [← h, mu_agrees]
  exact lightCone_inverse p _ hq.ne' h.symm

theorem mu_boundary (p : FourMomentum) (hp : FutureCausal p) (hz : p.e+p.pz ≤ 0) :
    p = boundaryRay p.e ∧ minkowski p p = 0 := by
  rcases future_shell_parametrization p _ hp.1 (Real.sq_sqrt hp.2).symm with h | ⟨_,h⟩
  · exact (hz.not_gt h.1).elim
  · exact ⟨h, (congrArg (fun a => minkowski a a) h).trans
      (boundaryRay_future_massless _ hp.1).2⟩

theorem mu_cross {q r : ℝ} (hq : 0 < q) (hr : 0 < r) (x y μ X Y ν : ℝ) :
    2 * minkowski (muMomentum q x y μ) (muMomentum r X Y ν) =
      q*r*((x-X)^2+(y-Y)^2) + μ*r/q + ν*q/r := by
  unfold minkowski muMomentum
  dsimp
  field_simp
  ring

end
end PhysCompress
