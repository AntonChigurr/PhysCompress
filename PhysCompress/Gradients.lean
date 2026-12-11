module

public import PhysCompress.OptimizationConstraints
public import Mathlib.Analysis.Convex.Deriv
public import Mathlib.Analysis.SpecialFunctions.Log.Deriv

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

def allocationDot (x y : LogAllocation ι) : ℝ := ∑ k, x k * y k

def allocationLine (z d : LogAllocation ι) (t : ℝ) : LogAllocation ι := z + t • d

def pairX (p : ι → NominalParticle) (i j : ι) (z : LogAllocation ι) : ℝ :=
  |(p i).x - (p j).x| + Real.exp (z (i,1)) + Real.exp (z (j,1))

def pairY (p : ι → NominalParticle) (i j : ι) (z : LogAllocation ι) : ℝ :=
  |(p i).y - (p j).y| + Real.exp (z (i,2)) + Real.exp (z (j,2))

def pairGradient (p : ι → NominalParticle) (i j : ι) (z : LogAllocation ι) : LogAllocation ι :=
  Real.exp (z (i,0)) • coordinateUnit (i,0) + Real.exp (z (j,0)) • coordinateUnit (j,0) +
  (2 * Real.exp (z (i,1)) * pairX p i j z / pairQ p i j z) • coordinateUnit (i,1) +
  (2 * Real.exp (z (j,1)) * pairX p i j z / pairQ p i j z) • coordinateUnit (j,1) +
  (2 * Real.exp (z (i,2)) * pairY p i j z / pairQ p i j z) • coordinateUnit (i,2) +
  (2 * Real.exp (z (j,2)) * pairY p i j z / pairQ p i j z) • coordinateUnit (j,2)

def constraintGradient (p : ι → NominalParticle) (z : LogAllocation ι) :
    OptConstraint ι → LogAllocation ι
  | .inl ij => pairGradient p ij.val.1 ij.val.2 z
  | .inr k => coordinateUnit k

omit [DecidableEq ι] in
theorem dot_add_left (x y d : LogAllocation ι) :
    allocationDot (x+y) d = allocationDot x d + allocationDot y d := by
  simp [allocationDot, add_mul, Finset.sum_add_distrib]

omit [DecidableEq ι] in
theorem dot_sub_left (x y d : LogAllocation ι) :
    allocationDot (x-y) d = allocationDot x d - allocationDot y d := by
  simp [allocationDot, sub_mul, Finset.sum_sub_distrib]

omit [DecidableEq ι] in
theorem dot_smul_left (a : ℝ) (x d : LogAllocation ι) :
    allocationDot (a • x) d = a * allocationDot x d := by
  simp [allocationDot, mul_assoc, Finset.mul_sum]

omit [DecidableEq ι] in
theorem dot_sub_right (g x y : LogAllocation ι) :
    allocationDot g (x-y) = allocationDot g x - allocationDot g y := by
  simp [allocationDot, mul_sub, Finset.sum_sub_distrib]

omit [DecidableEq ι] in
theorem dot_sum_left {κ : Type*} (s : Finset κ) (x : κ → LogAllocation ι) (d : LogAllocation ι) :
    allocationDot (∑ i ∈ s, x i) d = ∑ i ∈ s, allocationDot (x i) d := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [allocationDot]
  | insert a s ha ih => simp [Finset.sum_insert, ha, dot_add_left, ih]

theorem dot_unit_left (k : ι × Fin 3) (d : LogAllocation ι) :
    allocationDot (coordinateUnit k) d = d k := by
  simp [allocationDot,coordinateUnit,ite_mul,eq_comm]

theorem dot_unit_right (g : LogAllocation ι) (k : ι × Fin 3) :
    allocationDot g (coordinateUnit k) = g k := by
  simp [allocationDot,coordinateUnit,mul_ite,eq_comm]

theorem pair_directional_derivative (p : ι → NominalParticle) (ε : ℝ) (i j : ι)
    (z d : LogAllocation ι) :
    HasDerivAt (fun t => pairF p ε i j (allocationLine z d t))
      (allocationDot (pairGradient p i j z) d) 0 := by
  have coord (k : ι × Fin 3) :
      HasDerivAt (fun t : ℝ => (allocationLine z d t) k) (d k) 0 := by
    simpa [allocationLine] using ((hasDerivAt_id (0 : ℝ)).mul_const (d k)).const_add (z k)
  have he (k : ι × Fin 3) :
      HasDerivAt (fun t : ℝ => Real.exp ((allocationLine z d t) k))
        (Real.exp (z k) * d k) 0 := by
    simpa [allocationLine] using (coord k).exp
  have hx := (((he (i,1)).const_add (|(p i).x - (p j).x|)).add (he (j,1))).pow 2
  have hy := (((he (i,2)).const_add (|(p i).y - (p j).y|)).add (he (j,2))).pow 2
  have hq := hx.add hy
  have hqn : pairQ p i j (allocationLine z d 0) ≠ 0 := (pairQ_pos p i j _).ne'
  have hl := hq.log hqn
  have h := (((he (i,0)).add (he (j,0))).add hl).sub_const
    (Real.log ((1 + ε) * separation p i j))
  convert h using 1
  · rfl
  · simp [pairGradient, dot_add_left, dot_smul_left, dot_unit_left, allocationLine,
      pairQ, angularPolynomial, pairX, pairY, div_eq_mul_inv]
    ring

omit [Fintype ι] in
theorem pair_gradient_local (p : ι → NominalParticle) (i j : ι) (hij : i ≠ j)
    (z : LogAllocation ι) :
    pairGradient p i j z (i,0) = Real.exp (z (i,0)) ∧
    pairGradient p i j z (j,0) = Real.exp (z (j,0)) ∧
    pairGradient p i j z (i,1) = 2 * Real.exp (z (i,1)) * pairX p i j z / pairQ p i j z ∧
    pairGradient p i j z (j,1) = 2 * Real.exp (z (j,1)) * pairX p i j z / pairQ p i j z ∧
    pairGradient p i j z (i,2) = 2 * Real.exp (z (i,2)) * pairY p i j z / pairQ p i j z ∧
    pairGradient p i j z (j,2) = 2 * Real.exp (z (j,2)) * pairY p i j z / pairQ p i j z := by
  norm_num [pairGradient,coordinateUnit,Prod.mk.injEq,hij,hij.symm]

omit [Fintype ι] in
theorem pair_gradient_unrelated (p : ι → NominalParticle) (i j : ι) (z : LogAllocation ι)
    (k : ι × Fin 3) (hi : k.1 ≠ i) (hj : k.1 ≠ j) : pairGradient p i j z k = 0 := by
  obtain ⟨l,n⟩ := k
  simp [pairGradient,coordinateUnit,Prod.mk.injEq,hi,hj]

omit [Fintype ι] [DecidableEq ι] in
theorem allocation_line_convex {f : LogAllocation ι → ℝ} (hf : ConvexOn ℝ univ f)
    (z d : LogAllocation ι) : ConvexOn ℝ univ (fun t : ℝ => f (allocationLine z d t)) := by
  refine ⟨convex_univ, ?_⟩
  intro x _ y _ a b ha hb hab
  have he : allocationLine z d (a • x + b • y) =
      a • allocationLine z d x + b • allocationLine z d y := by
    funext k
    change z k + (a*x+b*y)*d k = a*(z k+x*d k)+b*(z k+y*d k)
    linarith only [congrArg (fun t => t * z k) hab]
  change f (allocationLine z d (a • x+b • y)) ≤ _
  rw [he]
  exact hf.2 (mem_univ _) (mem_univ _) ha hb hab

theorem pair_supporting (p : ι → NominalParticle) (ε : ℝ) (i j : ι) (x y : LogAllocation ι) :
    pairF p ε i j x + allocationDot (pairGradient p i j x) (y-x) ≤ pairF p ε i j y := by
  have hf := allocation_line_convex (pairF_convex p ε i j) x (y-x)
  have h := hf.le_slope_of_hasDerivAt (mem_univ (0 : ℝ)) (mem_univ (1 : ℝ))
    (by norm_num) (pair_directional_derivative p ε i j x (y-x))
  simp [slope_def_field,allocationLine, add_comm x] at h
  linarith only [h]

theorem constraint_supporting (p : ι → NominalParticle) (ε : ℝ) (cap x y : LogAllocation ι)
    (c : OptConstraint ι) :
    constraintValue p ε cap c x + allocationDot (constraintGradient p x c) (y-x) ≤
      constraintValue p ε cap c y := by
  rcases c with ij | k
  · exact pair_supporting p ε ij.val.1 ij.val.2 x y
  · rw [constraintGradient,dot_unit_left]
    change x k - cap k + (y k-x k) ≤ y k - cap k
    linarith

theorem constraint_directional_derivative (p : ι → NominalParticle) (ε : ℝ) (cap z d : LogAllocation ι)
    (c : OptConstraint ι) :
    HasDerivAt (fun t => constraintValue p ε cap c (allocationLine z d t))
      (allocationDot (constraintGradient p z c) d) 0 := by
  rcases c with ij | k
  · exact pair_directional_derivative p ε ij.val.1 ij.val.2 z d
  · rw [constraintGradient,dot_unit_left]
    simpa [allocationLine,constraintValue] using
      (((hasDerivAt_id (0 : ℝ)).mul_const (d k)).const_add (z k)).sub_const (cap k)

end
end PhysCompress
