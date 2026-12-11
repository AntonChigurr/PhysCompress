module

public import PhysCompress.LogSumExp

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

structure NominalParticle where
  q : ℝ
  x : ℝ
  y : ℝ

abbrev LogAllocation (ι : Type*) := (ι × Fin 3) → ℝ

def logRadiusEquiv (κ : Type*) : (κ → ℝ) ≃ {r : κ → ℝ // ∀ k, 0 < r k} where
  toFun z := ⟨fun k => Real.exp (z k), fun _ => Real.exp_pos _⟩
  invFun r k := Real.log (r.val k)
  left_inv _ := funext fun _ => Real.log_exp _
  right_inv r := Subtype.ext (funext fun k => Real.exp_log (r.property k))

variable {ι : Type*}

def allocate (p : ι → NominalParticle) (z : LogAllocation ι) (i : ι) : ChartParticle :=
  ⟨(p i).q, (p i).x, (p i).y, Real.exp (z (i, 0)), Real.exp (z (i, 1)), Real.exp (z (i, 2))⟩

def separation (p : ι → NominalParticle) (i j : ι) : ℝ :=
  |(p i).x - (p j).x| ^ 2 + |(p i).y - (p j).y| ^ 2

def axisWeight (d : ℝ) (k : Fin 3) : ℝ := ![d, 1, 1] k

def axisRate (x y : ℝ) (k : Fin 3) : ℝ := ![0, x, y] k

abbrev AngularTerm := Bool × Fin 3 × Fin 3

def angularWeight (dx dy : ℝ) (k : AngularTerm) : ℝ :=
  let d := if k.1 then dy else dx
  axisWeight d k.2.1 * axisWeight d k.2.2

def angularRate (x x' y y' : ℝ) (k : AngularTerm) : ℝ :=
  let a := if k.1 then y else x
  let b := if k.1 then y' else x'
  axisRate a b k.2.1 + axisRate a b k.2.2

def angularPolynomial (dx dy x x' y y' : ℝ) : ℝ :=
  (dx + Real.exp x + Real.exp x') ^ 2 + (dy + Real.exp y + Real.exp y') ^ 2

def pairQ (p : ι → NominalParticle) (i j : ι) (z : LogAllocation ι) : ℝ :=
  angularPolynomial (|(p i).x - (p j).x|) (|(p i).y - (p j).y|)
    (z (i, 1)) (z (j, 1)) (z (i, 2)) (z (j, 2))

def pairF (p : ι → NominalParticle) (ε : ℝ) (i j : ι) (z : LogAllocation ι) : ℝ :=
  Real.exp (z (i, 0)) + Real.exp (z (j, 0)) + Real.log (pairQ p i j z) -
    Real.log ((1 + ε) * separation p i j)

theorem allocate_valid (p : ι → NominalParticle) (z : LogAllocation ι) (i : ι)
    (hq : 0 < (p i).q) : (allocate p z i).Valid :=
  ⟨hq, (Real.exp_pos _).le, (Real.exp_pos _).le, (Real.exp_pos _).le⟩

theorem allocate_reference (p : ι → NominalParticle) (z : LogAllocation ι) (i j : ι) :
    referenceAngular (allocate p z i) (allocate p z j) = separation p i j := by
  rw [reference_angular_formula]
  rfl

theorem pairQ_eq_angularUpper (p : ι → NominalParticle) (i j : ι) (z : LogAllocation ι) :
    pairQ p i j z = angularUpper (allocate p z i) (allocate p z j) := by
  unfold pairQ angularUpper angularPolynomial allocate
  dsimp
  ring

theorem blend_coordinate (k : ι × Fin 3) : PreservesBlend (fun z : LogAllocation ι => z k) := by
  intro x y a b _
  rfl

theorem axis_exp_sum (d x y : ℝ) :
    (∑ k : Fin 3, axisWeight d k * Real.exp (axisRate x y k)) = d + Real.exp x + Real.exp y := by
  simp [Fin.sum_univ_succ, axisWeight, axisRate]
  ring

theorem axis_square_exp_sum (d x y : ℝ) :
    (∑ k : Fin 3 × Fin 3, (axisWeight d k.1 * axisWeight d k.2) *
      Real.exp (axisRate x y k.1 + axisRate x y k.2)) =
      (d + Real.exp x + Real.exp y) ^ 2 := by
  rw [Fintype.sum_prod_type, pow_two, ← axis_exp_sum, Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i _
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro j _
  rw [Real.exp_add]
  ring

theorem angular_exp_sum (dx dy x x' y y' : ℝ) :
    (∑ k : AngularTerm, angularWeight dx dy k * Real.exp (angularRate x x' y y' k)) =
      angularPolynomial dx dy x x' y y' := by
  rw [Fintype.sum_prod_type, Fintype.sum_bool]
  simp only [angularWeight, angularRate, Bool.false_eq_true, ite_false, ite_true]
  rw [axis_square_exp_sum, axis_square_exp_sum, add_comm]
  rfl

theorem angular_weight_nonneg (dx dy : ℝ) (hx : 0 ≤ dx) (hy : 0 ≤ dy) (k : AngularTerm) :
    0 ≤ angularWeight dx dy k := by
  rcases k with ⟨k, i, j⟩
  cases k <;> fin_cases i <;> fin_cases j <;> simp [angularWeight, axisWeight, hx, hy, mul_nonneg]

theorem angular_weight_positive (dx dy : ℝ) : angularWeight dx dy (false, 1, 1) = 1 := by
  simp [angularWeight, axisWeight]

theorem angular_rate_affine {E : Type*} [AddCommGroup E] [Module ℝ E]
    (x x' y y' : E → ℝ) (hx : PreservesBlend x) (hx' : PreservesBlend x')
    (hy : PreservesBlend y) (hy' : PreservesBlend y') (k : AngularTerm) :
    PreservesBlend (fun z => angularRate (x z) (x' z) (y z) (y' z) k) := by
  have axis (f g : E → ℝ) (hf : PreservesBlend f) (hg : PreservesBlend g) (i : Fin 3) :
      PreservesBlend (fun z => axisRate (f z) (g z) i) := by
    fin_cases i
    · exact blend_const 0
    · exact hf
    · exact hg
  rcases k with ⟨k, i, j⟩
  cases k
  · exact (axis x x' hx hx' i).add (axis x x' hx hx' j)
  · exact (axis y y' hy hy' i).add (axis y y' hy hy' j)

theorem pairQ_pos (p : ι → NominalParticle) (i j : ι) (z : LogAllocation ι) :
    0 < pairQ p i j z := by
  unfold pairQ angularPolynomial
  positivity

theorem pairQ_log_convex (p : ι → NominalParticle) (i j : ι) :
    ConvexOn ℝ univ (fun z => Real.log (pairQ p i j z)) := by
  let dx := |(p i).x - (p j).x|
  let dy := |(p i).y - (p j).y|
  let A := fun (k : AngularTerm) (z : LogAllocation ι) =>
    angularRate (z (i, 1)) (z (j, 1)) (z (i, 2)) (z (j, 2)) k
  have h := finite_log_sum_exp_convex Finset.univ (angularWeight dx dy) A
    (fun k _ => angular_weight_nonneg dx dy (abs_nonneg _) (abs_nonneg _) k)
    ⟨(false, 1, 1), Finset.mem_univ _, by rw [angular_weight_positive]; norm_num⟩
    (fun k _ => angular_rate_affine _ _ _ _ (blend_coordinate _) (blend_coordinate _)
      (blend_coordinate _) (blend_coordinate _) k)
  simpa only [A, angular_exp_sum, pairQ, dx, dy] using h

theorem pairF_convex (p : ι → NominalParticle) (ε : ℝ) (i j : ι) :
    ConvexOn ℝ univ (pairF p ε i j) := by
  have hi := (blend_coordinate (i, 0)).exp_convex
  have hj := (blend_coordinate (j, 0)).exp_convex
  refine ⟨convex_univ, ?_⟩
  intro x hx y hy a b ha hb hab
  have hi' := hi.2 hx hy ha hb hab
  have hj' := hj.2 hx hy ha hb hab
  have hq := (pairQ_log_convex p i j).2 hx hy ha hb hab
  simp only [smul_eq_mul] at hi' hj' hq ⊢
  unfold pairF
  nlinarith only [hi', hj', hq, congrArg (fun t => t * Real.log ((1 + ε) * separation p i j)) hab]

theorem pairF_criterion (p : ι → NominalParticle) (ε : ℝ) (i j : ι) (z : LogAllocation ι)
    (hε : 0 < 1 + ε) (hD : 0 < separation p i j) :
    pairF p ε i j z ≤ 0 ↔ NullCriterion (allocate p z i) (allocate p z j) ε := by
  unfold pairF NullCriterion
  rw [allocate_reference, ← pairQ_eq_angularUpper, sub_nonpos]
  change _ ↔ Real.exp (Real.exp (z (i, 0)) + Real.exp (z (j, 0))) * pairQ p i j z ≤ _
  have he := Real.exp_pos (Real.exp (z (i, 0)) + Real.exp (z (j, 0)))
  have hl := Real.log_mul he.ne' (pairQ_pos p i j z).ne'
  rw [Real.log_exp] at hl
  rw [← hl]
  exact Real.log_le_log_iff (mul_pos he (pairQ_pos p i j z)) (mul_pos hε hD)

theorem pairF_robust (p : ι → NominalParticle) (ε : ℝ) (i j : ι) (z : LogAllocation ι)
    (hε : 0 < 1 + ε) (hD : 0 < separation p i j) (hi : 0 < (p i).q) (hj : 0 < (p j).q) :
    pairF p ε i j z ≤ 0 ↔ NullRobust (allocate p z i) (allocate p z j) ε :=
  (pairF_criterion p ε i j z hε hD).trans
    (null_robust_iff _ _ _ (allocate_valid p z i hi) (allocate_valid p z j hj)).symm

end
end PhysCompress
