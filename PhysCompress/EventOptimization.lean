module

public import PhysCompress.ConvexAllocation

@[expose] public section

open Set
open scoped BigOperators

namespace PhysCompress

noncomputable section

variable {ι : Type*}

def Separated (p : ι → NominalParticle) : Prop :=
  ∀ i j, i ≠ j → 0 < separation p i j

def LogFeasible (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι) : Set (LogAllocation ι) :=
  {z | (∀ i j, i ≠ j → pairF p ε i j z ≤ 0) ∧ ∀ k, z k ≤ cap k}

theorem separation_pos_iff (p : ι → NominalParticle) (i j : ι) :
    0 < separation p i j ↔ ((p i).x, (p i).y) ≠ ((p j).x, (p j).y) := by
  rw [ne_eq, Prod.mk.injEq]
  unfold separation
  rw [sq_abs, sq_abs]
  constructor
  · rintro h ⟨hx, hy⟩
    simp [hx, hy] at h
  · intro h
    by_contra! h0
    apply h
    constructor
    · nlinarith [sq_nonneg ((p i).y - (p j).y)]
    · nlinarith [sq_nonneg ((p i).x - (p j).x)]

theorem log_feasible_convex (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι) :
    Convex ℝ (LogFeasible p ε cap) := by
  intro x hx y hy a b ha hb hab
  change (∀ i j, i ≠ j → pairF p ε i j (a • x + b • y) ≤ 0) ∧
    ∀ k, (a • x + b • y) k ≤ cap k
  constructor
  · intro i j hij
    have h := (pairF_convex p ε i j).2 (mem_univ x) (mem_univ y) ha hb hab
    exact h.trans (add_nonpos (mul_nonpos_of_nonneg_of_nonpos ha (hx.1 i j hij))
      (mul_nonpos_of_nonneg_of_nonpos hb (hy.1 i j hij)))
  · intro k
    change a * x k + b * y k ≤ cap k
    calc
      _ ≤ a * cap k + b * cap k :=
        add_le_add (mul_le_mul_of_nonneg_left (hx.2 k) ha) (mul_le_mul_of_nonneg_left (hy.2 k) hb)
      _ = cap k := by rw [← add_mul, hab, one_mul]

theorem log_feasible_physical [Fintype ι] [DecidableEq ι] (p : ι → NominalParticle)
    (ε : ℝ) (cap z : LogAllocation ι) (hq : ∀ i, 0 < (p i).q) (hD : Separated p)
    (hε : 0 < 1 + ε) :
    z ∈ LogFeasible p ε cap ↔
      (∀ k, z k ≤ cap k) ∧ EventRobust Finset.univ (allocate p z) ε := by
  rw [event_robust_iff _ _ _ (fun i _ => allocate_valid p z i (hq i))]
  constructor
  · intro h
    exact ⟨h.2, fun i _ j _ hij => (pairF_criterion p ε i j z hε (hD i j hij)).mp (h.1 i j hij)⟩
  · intro h
    exact ⟨fun i j hij => (pairF_criterion p ε i j z hε (hD i j hij)).mpr
      (h.2 i (Finset.mem_univ _) j (Finset.mem_univ _) hij), h.1⟩

theorem allocated_criterion_mono (p : ι → NominalParticle) (ε : ℝ)
    (x y : LogAllocation ι) (hxy : x ≤ y) (i j : ι)
    (hy : NullCriterion (allocate p y i) (allocate p y j) ε) :
    NullCriterion (allocate p x i) (allocate p x j) ε := by
  unfold NullCriterion at *
  rw [allocate_reference, ← pairQ_eq_angularUpper]
  rw [allocate_reference, ← pairQ_eq_angularUpper] at hy
  have hxq : pairQ p i j x ≤ pairQ p i j y := by
    unfold pairQ angularPolynomial
    apply add_le_add <;> apply pow_le_pow_left₀ (by positivity)
    · exact add_le_add (add_le_add_right (Real.exp_le_exp.mpr (hxy (i, 1))) _)
        (Real.exp_le_exp.mpr (hxy (j, 1)))
    · exact add_le_add (add_le_add_right (Real.exp_le_exp.mpr (hxy (i, 2))) _)
        (Real.exp_le_exp.mpr (hxy (j, 2)))
  apply LE.le.trans _ hy
  apply mul_le_mul _ hxq (pairQ_pos p i j x).le (Real.exp_pos _).le
  exact Real.exp_le_exp.mpr (add_le_add (Real.exp_le_exp.mpr (hxy (i, 0)))
    (Real.exp_le_exp.mpr (hxy (j, 0))))

theorem log_feasible_downward (p : ι → NominalParticle) (ε : ℝ) (cap x y : LogAllocation ι)
    (hD : Separated p) (hε : 0 < 1 + ε) (hxy : x ≤ y) (hy : y ∈ LogFeasible p ε cap) :
    x ∈ LogFeasible p ε cap := by
  refine ⟨fun i j hij => ?_, fun k => (hxy k).trans (hy.2 k)⟩
  exact (pairF_criterion p ε i j x hε (hD i j hij)).mpr (allocated_criterion_mono p ε x y hxy i j
    ((pairF_criterion p ε i j y hε (hD i j hij)).mp (hy.1 i j hij)))

theorem pairF_continuous (p : ι → NominalParticle) (ε : ℝ) (i j : ι) :
    Continuous (pairF p ε i j) := by
  have hq : Continuous (pairQ p i j) := by unfold pairQ angularPolynomial; fun_prop
  exact (((Real.continuous_exp.comp (continuous_apply (i, 0))).add
    (Real.continuous_exp.comp (continuous_apply (j, 0)))).add
    (hq.log (fun z => (pairQ_pos p i j z).ne'))).sub continuous_const

theorem log_feasible_closed (p : ι → NominalParticle) (ε : ℝ) (cap : LogAllocation ι) :
    IsClosed (LogFeasible p ε cap) := by
  have h : LogFeasible p ε cap =
      (⋂ i, ⋂ j, ⋂ (_ : i ≠ j), {z | pairF p ε i j z ≤ 0}) ∩
      (⋂ k, {z : LogAllocation ι | z k ≤ cap k}) := by
    ext z
    simp [LogFeasible]
  rw [h]
  exact (isClosed_iInter fun i => isClosed_iInter fun j => isClosed_iInter fun _ =>
    isClosed_le (pairF_continuous p ε i j) continuous_const).inter
    (isClosed_iInter fun k => isClosed_le (continuous_apply k) continuous_const)

end
end PhysCompress
