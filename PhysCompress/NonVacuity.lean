module

public import PhysCompress.Certificates

@[expose] public section

open scoped BigOperators

namespace PhysCompress.NonVacuity

noncomputable section

def event (scale : ℝ) : Fin 3 → FourMomentum :=
  ![⟨scale, scale, 0, 0⟩, ⟨1, -1, 0, 0⟩, ⟨1, 0, 1, 0⟩]

theorem event_physical (scale : ℝ) (h : 0 < scale) (i : Fin 3) :
    0 < (event scale i).e ∧ FutureCausal (event scale i) ∧
      minkowski (event scale i) (event scale i) = 0 := by
  fin_cases i <;> norm_num [event, FutureCausal, minkowski, h, h.le]

theorem original_distinct (i j : Fin 3) (hij : i ≠ j) : event 1 i ≠ event 1 j := by
  fin_cases i <;> fin_cases j <;>
    norm_num [event, FourMomentum.mk.injEq] at *

theorem original_cross_positive (i j : Fin 3) (hij : i ≠ j) :
    0 < 2 * minkowski (event 1 i) (event 1 j) := by
  fin_cases i <;> fin_cases j <;> norm_num [event, minkowski] at *

theorem accepted_event_differs : event (21 / 20) ≠ event 1 := by
  intro h
  have he := congrArg (fun p : Fin 3 → FourMomentum => (p 0).e) h
  norm_num [event] at he

theorem accepted_pairwise (i j : Fin 3) (hij : i ≠ j) :
    |minkowski (event (21 / 20) i) (event (21 / 20) j) -
      minkowski (event 1 i) (event 1 j)| ≤ (1 / 10) * minkowski (event 1 i) (event 1 j) := by
  fin_cases i <;> fin_cases j <;> norm_num [event, minkowski] at *

theorem accepted_all_subsets (s : Finset (Fin 3)) :
    |invariantMassSq s (event (21 / 20)) - invariantMassSq s (event 1)| ≤
      (1 / 10) * invariantMassSq s (event 1) := by
  exact (massless_pair_constraints_iff Finset.univ (event 1) (event (21 / 20)) (1 / 10)
    (fun i _ => (event_physical 1 (by norm_num) i).2.2)
    (fun i _ => (event_physical (21 / 20) (by norm_num) i).2.2)).mp
    (fun i _ j _ => accepted_pairwise i j) s (Finset.subset_univ s)

theorem rejected_pairwise :
    ¬ |minkowski (event 2 0) (event 2 1) - minkowski (event 1 0) (event 1 1)| ≤
      (1 / 10) * minkowski (event 1 0) (event 1 1) := by
  norm_num [event, minkowski]

theorem rejected_subset :
    ¬ |invariantMassSq {0, 1} (event 2) - invariantMassSq {0, 1} (event 1)| ≤
      (1 / 10) * invariantMassSq {0, 1} (event 1) := by
  rw [invariantMassSq_pair _ _ _ (by decide), invariantMassSq_pair _ _ _ (by decide)]
  norm_num [event, minkowski]

def collinear (scale : ℝ) : Fin 2 → FourMomentum :=
  ![boundaryRay scale, boundaryRay 2]

theorem collinear_physical (scale : ℝ) (h : 0 < scale) (i : Fin 2) :
    0 < (collinear scale i).e ∧ FutureCausal (collinear scale i) ∧
      minkowski (collinear scale i) (collinear scale i) = 0 := by
  fin_cases i <;> norm_num [collinear, boundaryRay, FutureCausal, minkowski, h, h.le]

theorem collinear_zero_cross (scale : ℝ) (i j : Fin 2) :
    minkowski (collinear scale i) (collinear scale j) = 0 := by
  fin_cases i <;> fin_cases j <;> simp [collinear, boundaryRay, minkowski]

theorem collinear_changed :
    collinear 3 ≠ collinear 1 ∧
    (collinear 1 0).e < (collinear 1 1).e ∧
    (collinear 3 1).e < (collinear 3 0).e := by
  refine ⟨?_, ?_, ?_⟩
  · intro h
    have he := congrArg (fun p : Fin 2 → FourMomentum => (p 0).e) h
    norm_num [collinear, boundaryRay] at he
  · norm_num [collinear, boundaryRay]
  · norm_num [collinear, boundaryRay]

theorem collinear_zero_tolerance (s : Finset (Fin 2)) :
    invariantMassSq s (collinear 3) = invariantMassSq s (collinear 1) := by
  have h := relative_error_all_subsets Finset.univ (collinear 1) (collinear 3) 0
    (fun i _ j _ => by simp [collinear_zero_cross]) s (Finset.subset_univ s)
  exact sub_eq_zero.mp (by simpa using h)

theorem massive_coordinates :
    momentum 2 (1 / 2) 0 1 = ⟨3 / 2, 1, 0, 1 / 2⟩ ∧
    momentum 2 0 (1 / 2) 1 = ⟨3 / 2, 0, 1, 1 / 2⟩ ∧
    momentum 1 0 0 2 = ⟨5 / 2, 0, 0, -3 / 2⟩ := by
  norm_num [momentum]

theorem massive_shells :
    minkowski (momentum 2 (1 / 2) 0 1) (momentum 2 (1 / 2) 0 1) = 1 ∧
    minkowski (momentum 2 0 (1 / 2) 1) (momentum 2 0 (1 / 2) 1) = 1 ∧
    minkowski (momentum 1 0 0 2) (momentum 1 0 0 2) = 4 := by
  refine ⟨?_, ?_, ?_⟩ <;> rw [mass_shell _ _ _ _ (by norm_num)] <;> norm_num

theorem massive_identity_values :
    2 * minkowski (momentum 2 (1 / 2) 0 1) (momentum 1 0 0 2) = 9 ∧
    2 * minkowski (momentum 2 0 (1 / 2) 1) (momentum 1 0 0 2) = 9 := by
  constructor <;> rw [massive_pair_identity _ _ _ _ _ _ _ _ (by norm_num) (by norm_num)] <;>
    norm_num

def restEvent (_ : Fin 3) : FourMomentum := ⟨1, 0, 0, 0⟩

def axisEvent : Fin 3 → FourMomentum :=
  ![⟨5 / 4, 3 / 4, 0, 0⟩, ⟨5 / 4, 0, 3 / 4, 0⟩, ⟨5 / 4, 0, 0, 3 / 4⟩]

theorem naive_individual_shells (i : Fin 3) :
    FutureCausal (restEvent i) ∧ FutureCausal (axisEvent i) ∧
    minkowski (restEvent i) (restEvent i) = 1 ∧ minkowski (axisEvent i) (axisEvent i) = 1 := by
  fin_cases i <;> norm_num [restEvent, axisEvent, FutureCausal, minkowski]

theorem naive_pair_values (i j : Fin 3) (hij : i ≠ j) :
    invariantMassSq {i, j} restEvent = 4 ∧ invariantMassSq {i, j} axisEvent = 41 / 8 := by
  rw [invariantMassSq_pair _ _ _ hij, invariantMassSq_pair _ _ _ hij]
  fin_cases i <;> fin_cases j <;> norm_num [restEvent, axisEvent, minkowski] at *

theorem naive_every_pair (i j : Fin 3) (hij : i ≠ j) :
    |invariantMassSq {i, j} axisEvent - invariantMassSq {i, j} restEvent| =
      (9 / 32) * invariantMassSq {i, j} restEvent := by
  obtain ⟨h, h'⟩ := naive_pair_values i j hij
  rw [h, h']
  norm_num

theorem naive_cross_exceeds :
    ¬ |gram axisEvent (0, 1) - gram restEvent (0, 1)| ≤ (9 / 32) * gram restEvent (0, 1) := by
  norm_num [gram, restEvent, axisEvent, minkowski]

theorem naive_triple_values :
    invariantMassSq Finset.univ restEvent = 9 ∧
      invariantMassSq Finset.univ axisEvent = 99 / 8 := by
  norm_num [invariantMassSq, totalMomentum, Fin.sum_univ_succ, restEvent, axisEvent, minkowski]

theorem naive_triple_rejected :
    |invariantMassSq Finset.univ axisEvent - invariantMassSq Finset.univ restEvent| =
      (3 / 8) * invariantMassSq Finset.univ restEvent ∧
    ¬ |invariantMassSq Finset.univ axisEvent - invariantMassSq Finset.univ restEvent| ≤
      (9 / 32) * invariantMassSq Finset.univ restEvent := by
  rw [naive_triple_values.1, naive_triple_values.2]
  norm_num

/-- Positive residual above the relative allowance for one ordered Gram entry. -/
def allowance (ij : Fin 3 × Fin 3) : ℝ :=
  max 0 (|gram (event 2) ij - gram (event 1) ij| - (1 / 10) * gram (event 1) ij)

theorem ordered_allowances :
    allowance (0, 1) = 9 / 5 ∧ allowance (1, 0) = 9 / 5 ∧
    allowance (0, 2) = 9 / 10 ∧ allowance (2, 0) = 9 / 10 ∧
    allowance (1, 2) = 0 ∧ allowance (2, 1) = 0 := by
  norm_num [allowance, gram, event, minkowski]

theorem ordered_budget :
    (∑ ij ∈ crossPairs (Finset.univ : Finset (Fin 3)), allowance ij) = 27 / 5 := by
  rw [crossPairs, Finset.sum_filter, Finset.sum_product]
  norm_num [Fin.sum_univ_succ, allowance, gram, event, minkowski]

theorem mixed_accepts (s : Finset (Fin 3)) :
    |invariantMassSq s (event 2) - invariantMassSq s (event 1)| ≤
      (1 / 10) * invariantMassSq s (event 1) + 27 / 5 := by
  exact mixed_error_certificate Finset.univ (event 1) (event 2) (1 / 10) (27 / 5) allowance
    (by norm_num)
    (fun i _ => (event_physical 1 (by norm_num) i).2.1)
    (fun i _ => (event_physical 2 (by norm_num) i).2.2.trans
      (event_physical 1 (by norm_num) i).2.2.symm)
    (fun _ _ => le_max_left _ _) (by rw [ordered_budget])
    (fun ij _ => by
      have h := le_max_right (0 : ℝ)
        (|gram (event 2) ij - gram (event 1) ij| - (1 / 10) * gram (event 1) ij)
      unfold allowance
      linarith) s (Finset.subset_univ s)

theorem mixed_triple_error :
    |invariantMassSq Finset.univ (event 2) - invariantMassSq Finset.univ (event 1)| = 6 := by
  norm_num [invariantMassSq, totalMomentum, Fin.sum_univ_succ, event, minkowski]

theorem mixed_zero_budget_fails :
    ¬ |invariantMassSq Finset.univ (event 2) - invariantMassSq Finset.univ (event 1)| ≤
        (1 / 10) * invariantMassSq Finset.univ (event 1) + 0 := by
  rw [mixed_triple_error]
  norm_num [invariantMassSq, totalMomentum, Fin.sum_univ_succ, event, minkowski]

theorem missing_shell_fails :
    crossPairs ({0} : Finset (Fin 3)) = ∅ ∧
    ¬ |invariantMassSq {0} restEvent - invariantMassSq {0} (event 1)| ≤
        (1 / 10) * invariantMassSq {0} (event 1) := by
  constructor
  · simp [crossPairs]
  · norm_num [invariantMassSq, totalMomentum, restEvent, event, minkowski]

/-- The third momentum is parallel to the first and contributes a large unchanged
Gram entry with the second. -/
def signedBudgetEvent (scale : ℝ) : Fin 3 → FourMomentum :=
  ![⟨scale, scale, 0, 0⟩, ⟨1, -1, 0, 0⟩, ⟨10, 10, 0, 0⟩]

def signedAllowance (ij : Fin 3 × Fin 3) : ℝ :=
  if ij = (0, 1) ∨ ij = (1, 0) then 9 / 5
  else if ij = (1, 2) ∨ ij = (2, 1) then -9 / 5 else 0

theorem signed_budget_counterexample :
    (∀ i : Fin 3, FutureCausal (signedBudgetEvent 1 i) ∧
      minkowski (signedBudgetEvent 2 i) (signedBudgetEvent 2 i) =
        minkowski (signedBudgetEvent 1 i) (signedBudgetEvent 1 i)) ∧
    (∀ ij ∈ crossPairs (Finset.univ : Finset (Fin 3)),
      |gram (signedBudgetEvent 2) ij - gram (signedBudgetEvent 1) ij| ≤
        (1 / 10) * gram (signedBudgetEvent 1) ij + signedAllowance ij) ∧
    (∑ ij ∈ crossPairs (Finset.univ : Finset (Fin 3)), signedAllowance ij) = 0 ∧
    ¬ |invariantMassSq {0, 1} (signedBudgetEvent 2) -
          invariantMassSq {0, 1} (signedBudgetEvent 1)| ≤
        (1 / 10) * invariantMassSq {0, 1} (signedBudgetEvent 1) + 0 := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro i
    fin_cases i <;> norm_num [signedBudgetEvent, FutureCausal, minkowski]
  · rintro ⟨i, j⟩ _
    fin_cases i <;> fin_cases j <;>
      norm_num [gram, signedBudgetEvent, minkowski, signedAllowance, Prod.ext_iff]
  · rw [crossPairs, Finset.sum_filter, Finset.sum_product]
    norm_num [Fin.sum_univ_succ, signedAllowance, Prod.ext_iff]
  · rw [invariantMassSq_pair _ _ _ (by decide), invariantMassSq_pair _ _ _ (by decide)]
    norm_num [signedBudgetEvent, minkowski]

theorem negative_diagonal_fails :
    ¬ |invariantMassSq {0} (fun _ : Fin 3 => ⟨0, 1, 0, 0⟩) -
        invariantMassSq {0} (fun _ : Fin 3 => ⟨0, 1, 0, 0⟩)| ≤
      (1 / 10) * invariantMassSq {0} (fun _ : Fin 3 => ⟨0, 1, 0, 0⟩) := by
  norm_num [invariantMassSq, totalMomentum, minkowski]

theorem negative_tolerance_fails :
    ¬ |invariantMassSq {0} restEvent - invariantMassSq {0} restEvent| ≤
      (-1 / 10) * invariantMassSq {0} restEvent := by
  norm_num [invariantMassSq, totalMomentum, restEvent, minkowski]

theorem massive_chart_physical :
    FutureCausal (momentum 2 (1 / 2) 0 1) ∧
    FutureCausal (momentum 2 0 (1 / 2) 1) ∧ FutureCausal (momentum 1 0 0 2) := by
  exact ⟨momentum_futureCausal _ _ _ _ (by norm_num),
    momentum_futureCausal _ _ _ _ (by norm_num), momentum_futureCausal _ _ _ _ (by norm_num)⟩

theorem empty_subset (p : Fin 3 → FourMomentum) : invariantMassSq ∅ p = 0 := by
  simp [invariantMassSq, totalMomentum, minkowski]

theorem singleton_massless (i : Fin 3) :
    invariantMassSq {i} (event 1) = 0 ∧ invariantMassSq {i} (event (21 / 20)) = 0 := by
  simpa [invariantMassSq, totalMomentum] using
    And.intro (event_physical 1 (by norm_num) i).2.2
      (event_physical (21 / 20) (by norm_num) i).2.2

theorem chart_boundaries :
    (boundaryRay 2).e + (boundaryRay 2).pz = 0 ∧
    FutureCausal (boundaryRay 2) ∧ minkowski (boundaryRay 2) (boundaryRay 2) = 0 ∧
    boundaryRay 2 ≠ massless 0 1 1 ∧
    momentum 2 0 (1 / 2) 1 = ⟨3 / 2, 0, 1, 1 / 2⟩ := by
  refine ⟨by norm_num [boundaryRay], (boundaryRay_future_massless 2 (by norm_num)).1,
    (boundaryRay_future_massless 2 (by norm_num)).2, ?_, massive_coordinates.2.1⟩
  intro h
  have he := congrArg FourMomentum.e h
  norm_num [boundaryRay, massless, momentum] at he

theorem chart_inverse_example :
    momentum 2 (1 / 2) 0 1 = ⟨3 / 2, 1, 0, 1 / 2⟩ := by
  let p : FourMomentum := ⟨3 / 2, 1, 0, 1 / 2⟩
  have h := lightCone_inverse p 1 (by norm_num [p]) (by norm_num [p, minkowski])
  norm_num [p] at h
  exact h

theorem zero_chart_nonzero_mass_fails :
    minkowski (momentum 0 1 1 1) (momentum 0 1 1 1) ≠ 1 := by
  norm_num [momentum, minkowski]

end

end PhysCompress.NonVacuity
