module

public import PhysCompress.CorrelatedConvexity

@[expose] public section

namespace PhysCompress

noncomputable section

def witnessTree : RootedTree (Fin 4) where
  root := 0
  parent := ![0, 0, 1, 1]
  rank := fun i => i.val
  parent_root := rfl
  decreases := by intro v h; fin_cases v <;> first | contradiction | decide
  path := ![[], [1], [2,1], [3,1]]
  path_root := rfl
  path_step := by intro v h; fin_cases v <;> first | contradiction | rfl

def witnessEvent : TreeEvent (Fin 4) (Fin 4) :=
  ⟨witnessTree, fun i => if i = 1 then 3 else 2, ![0, 0, 1, 0], fun _ => 0,
    fun i => i.val + 1⟩

def witnessRadii : TreeRadii (Fin 4) (Fin 4) :=
  ⟨1 / 10, 0, ![0, 1 / 10, 1 / 1000, 1 / 1000], fun _ => 0, fun _ => 0⟩

def witnessErrors : TreeErrors (Fin 4) (Fin 4) :=
  ⟨1 / 10, 0, ![0, 1 / 10, 1 / 1000, -(1 / 1000)], fun _ => 0, fun _ => 0⟩

theorem witness_root_cancels :
    witnessEvent.correctedX witnessErrors 2 - witnessEvent.correctedX witnessErrors 3 =
      witnessEvent.correctedX { witnessErrors with rootX := 0 } 2 -
        witnessEvent.correctedX { witnessErrors with rootX := 0 } 3 := by
  simp [TreeEvent.correctedX, RootedTree.restore]

theorem witness_shared_edge_cancels : witnessTree.pathSign 2 3 1 = 0 ∧ witnessErrors.x 1 ≠ 0 := by
  constructor
  · apply witnessTree.pathSign_shared <;> decide
  · norm_num [witnessErrors, Matrix.cons_val]

theorem witness_branch_attained :
    (∀ v, |witnessErrors.x v| ≤ witnessRadii.x v) ∧
    witnessTree.pathError 2 3 witnessErrors.x = 1 / 500 := by
  constructor
  · intro v
    fin_cases v <;> norm_num [witnessErrors, witnessRadii, Matrix.cons_val]
  · norm_num [RootedTree.pathError, RootedTree.pathSign, RootedTree.edges, witnessTree,
      witnessErrors, Fin.sum_univ_succ, Matrix.cons_val]

theorem witness_nonnegative : witnessRadii.Nonneg := by
  refine ⟨by norm_num [witnessRadii], le_rfl, ?_, fun _ => le_rfl, fun _ => le_rfl⟩
  intro v
  fin_cases v <;> norm_num [witnessRadii, Matrix.cons_val]

theorem witness_admissible : witnessRadii.Admits witnessErrors := by
  exact ⟨by norm_num [witnessRadii, witnessErrors], by simp [witnessRadii, witnessErrors],
    witness_branch_attained.1, fun _ => by simp [witnessRadii, witnessErrors],
    fun _ => by simp [witnessRadii, witnessErrors]⟩

theorem witness_one_percent : witnessEvent.criterion witnessRadii (1/100) 0 1 := by
  norm_num [TreeEvent.criterion, NullCriterion, angularUpper, referenceAngular, angularSq,
    unchanged, TreeEvent.proxy, TreeEvent.endpoint, RootedTree.pathRadius, RootedTree.pathSign,
    RootedTree.edges, witnessEvent, witnessTree, witnessRadii, Fin.sum_univ_succ, Matrix.cons_val]

theorem witness_actual_pair :
    |witnessEvent.pair witnessErrors 0 1 -
      2 * minkowski (witnessEvent.original 0) (witnessEvent.original 1)| ≤
      (1/100) * (2 * minkowski (witnessEvent.original 0) (witnessEvent.original 1)) := by
  exact ((witnessEvent.pair_robust_iff witnessRadii witness_nonnegative (1/100) 0 1
    (by norm_num [witnessEvent]) (by norm_num [witnessEvent]) (by decide)).mpr
    witness_one_percent) _ witness_admissible

theorem witness_rejected :
    ¬ witnessEvent.criterion { witnessRadii with x := ![0,0,1,1] } (1/100) 0 1 := by
  norm_num [TreeEvent.criterion, NullCriterion, angularUpper, referenceAngular, angularSq,
    unchanged, TreeEvent.proxy, TreeEvent.endpoint, RootedTree.pathRadius, RootedTree.pathSign,
    RootedTree.edges, witnessEvent, witnessTree, witnessRadii, Fin.sum_univ_succ, Matrix.cons_val]

theorem witness_excess_exists :
    let r : TreeRadii (Fin 4) (Fin 4) := { witnessRadii with x := ![0,0,1,1] }
    ∃ e, r.Admits e ∧
      (1/100) * (2 * minkowski (witnessEvent.original 0) (witnessEvent.original 1)) <
      |witnessEvent.pair e 0 1 -
        2 * minkowski (witnessEvent.original 0) (witnessEvent.original 1)| := by
  classical
  dsimp only
  by_contra! h
  apply witness_rejected
  apply (witnessEvent.pair_robust_iff _ ?_ (1/100) 0 1
    (by norm_num [witnessEvent]) (by norm_num [witnessEvent]) (by decide)).mp h
  refine ⟨witness_nonnegative.1, le_rfl, ?_, fun _ => le_rfl, fun _ => le_rfl⟩
  intro v
  fin_cases v <;> norm_num [Matrix.cons_val]

theorem witness_three_collinear (e : TreeErrors (Fin 4) (Fin 4)) :
    witnessEvent.pair e 0 2 = 0 ∧ witnessEvent.pair e 0 3 = 0 ∧ witnessEvent.pair e 2 3 = 0 :=
  ⟨witnessEvent.shared_pair_zero e 0 2 (by decide), witnessEvent.shared_pair_zero e 0 3 (by decide),
    witnessEvent.shared_pair_zero e 2 3 (by decide)⟩

theorem witness_cap_violation :
    (1/1000 : ℝ) < |witnessEvent.correctedX witnessErrors 2 - witnessEvent.x 2| := by
  change (1/1000 : ℝ) < |witnessEvent.tree.restore _ _ _ - _|
  rw [witnessEvent.tree.coordinate_error]
  norm_num [RootedTree.edges, witnessEvent, witnessTree, witnessErrors, Matrix.cons_val,
    Finset.sum_insert]

theorem witness_independent_box_insufficient :
    witnessEvent.criterion witnessRadii (1/100) 0 1 ∧
      ¬ NullCriterion
        { witnessEvent.proxy witnessRadii 0 1 with
          a := witnessTree.coordinateRadius witnessRadii.rootX witnessRadii.x 2 }
        { witnessEvent.endpoint witnessRadii 1 with
          a := witnessTree.coordinateRadius witnessRadii.rootX witnessRadii.x 3 } (1/100) := by
  refine ⟨witness_one_percent, ?_⟩
  norm_num [NullCriterion, angularUpper, referenceAngular, angularSq, unchanged, TreeEvent.proxy,
    TreeEvent.endpoint, RootedTree.coordinateRadius, RootedTree.edges, RootedTree.pathRadius,
    RootedTree.pathSign, witnessEvent, witnessTree, witnessRadii, Matrix.cons_val,
    Finset.sum_insert, Fin.sum_univ_succ]

end
end PhysCompress
