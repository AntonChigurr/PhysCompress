module

public import PhysCompress.MassiveTreeConvexity
public import PhysCompress.MassiveSharedDirections
public import PhysCompress.MassiveRationalSemantics
public import PhysCompress.CorrelatedWitnesses
public import PhysCompress.ExtremaWitnesses

@[expose] public section

namespace PhysCompress.MassiveExamples

noncomputable section

open MassiveTree

def mixed : MassiveTree (Fin 4) (Fin 4) :=
  ⟨witnessEvent, ![1,0,4,0], by intro i; simp [witnessEvent]; positivity,
    by intro i; fin_cases i <;> norm_num [Matrix.cons_val]⟩

theorem physical_mixed :
    mixed.μ 0 = 1 ∧ mixed.μ 1 = 0 ∧ (mixed.source 0).px = 1 ∧
    ∀ i, FutureCausal (mixed.source i) := by
  refine ⟨rfl,rfl,?_,fun i => (mixed.source_shell i).1⟩
  norm_num [source, muMomentum, mixed, witnessEvent, Matrix.cons_val]

theorem nontrivial_shell :
    witnessRadii.Admits witnessErrors ∧ (mixed.restored witnessErrors 0).px ≠ (mixed.source 0).px ∧
    minkowski (mixed.restored witnessErrors 0) (mixed.restored witnessErrors 0) = 1 := by
  refine ⟨witness_admissible, ?_, (mixed.restored_shell _ _).2⟩
  have h := witness_cap_violation
  rw [physical_mixed.2.2.1]
  change 1 / 1000 < |witnessEvent.correctedX witnessErrors 2 - 1| at h
  have hn : witnessEvent.correctedX witnessErrors 2 ≠ 1 := by
    intro he
    rw [he, sub_self, abs_zero] at h
    norm_num at h
  change witnessEvent.q 0 * Real.exp (witnessErrors.energy 0) *
    witnessEvent.correctedX witnessErrors 2 ≠ 1
  simpa [witnessEvent, witnessErrors] using hn

theorem cancellation :
    witnessErrors.rootX ≠ 0 ∧ witnessErrors.x 1 ≠ 0 ∧
    mixed.correctedX witnessErrors 2 - mixed.correctedX witnessErrors 3 = 1 + 1/500 := by
  have h := witnessTree.pair_error witnessEvent.x witnessErrors.rootX witnessErrors.x 2 3
  rw [witness_branch_attained.2] at h
  refine ⟨by norm_num [witnessErrors], witness_shared_edge_cancels.2, ?_⟩
  change mixed.correctedX witnessErrors 2 - mixed.correctedX witnessErrors 3 - (1-0) = _ at h
  linarith

theorem shared_masses :
    mixed.vertex 0 = mixed.vertex 2 ∧ mixed.vertex 2 = mixed.vertex 3 ∧
    0 < mixed.cross 0 2 ∧ 0 < mixed.cross 0 3 ∧
    (∀ e, mixed.changed e 0 3 =
      Real.exp (e.energy 3) * 4 / Real.exp (e.energy 0)) := by
  refine ⟨by decide, by decide,
    (mixed.shared_positive _ _ (by decide) (Or.inl zero_lt_one)).2,
    (mixed.shared_positive _ _ (by decide) (Or.inl zero_lt_one)).2, ?_⟩
  intro e
  have h := mixed.shared_group {0,2,3} 2 (by
    intro i hi
    simp at hi
    rcases hi with rfl | rfl | rfl <;> decide) e 0 (by simp) 3 (by simp)
  rw [h]
  norm_num [mixed, witnessEvent, Matrix.cons_val]
  ring

set_option maxHeartbeats 3200000 in
theorem one_percent (i j : Fin 4) (h : i ≠ j) :
    mixed.criterion witnessRadii (1/100) i j := by
  apply mixed.sufficient witnessRadii witness_nonnegative
  · intro s t
    rw [mixed.reference]
    fin_cases i <;> fin_cases j <;> first | contradiction |
      norm_num [corner, massiveEnergy, U, D, K, B, A, dx, dy, mixed, witnessEvent,
        witnessTree, witnessRadii, RootedTree.pathRadius, RootedTree.pathSign,
        RootedTree.edges, Fin.sum_univ_succ, Matrix.cons_val]
  · rw [mixed.reference]
    fin_cases i <;> fin_cases j <;> first | contradiction |
      norm_num [loss, D, K, B, A, dx, dy, mixed, witnessEvent,
        witnessTree, witnessRadii, RootedTree.pathRadius, RootedTree.pathSign,
        RootedTree.edges, Fin.sum_univ_succ, Matrix.cons_val]

theorem every_subset (e : TreeErrors (Fin 4) (Fin 4)) (he : witnessRadii.Admits e)
    (s : Finset (Fin 4)) :
    |invariantMassSq s (mixed.restored e) - invariantMassSq s mixed.source| ≤
      (1/100) * invariantMassSq s mixed.source := by
  have h := mixed.subset_bound witnessRadii witness_nonnegative (by norm_num : (0:ℝ) ≤ 1/100)
    Finset.univ (fun i _ j _ => one_percent i j) e he s (Finset.subset_univ _)
  exact h.1.trans h.2

theorem attained :
    (∃ e, witnessRadii.Admits e ∧ mixed.changed e 0 1 = mixed.upper witnessRadii 0 1) ∧
    (∃ e, witnessRadii.Admits e ∧ mixed.changed e 0 1 = mixed.lower witnessRadii 0 1) :=
  (mixed.extrema _ witness_nonnegative 0 1 (by decide)).2

theorem excessive :
    let r := {witnessRadii with x := ![0,0,1,1]}
    ∃ e, r.Admits e ∧ (1/100)*mixed.cross 0 1 < |mixed.changed e 0 1 - mixed.cross 0 1| := by
  intro r
  have hr : r.Nonneg := by
    refine ⟨witness_nonnegative.1, le_rfl, ?_, fun _ => le_rfl, fun _ => le_rfl⟩
    intro v
    fin_cases v <;> norm_num [r, Matrix.cons_val]
  by_contra! h
  have hh := ((mixed.robust_iff r hr (by norm_num : (0:ℝ) ≤ 1/100) 0 1 (by decide)).mp h).1
  rw [mixed.upper_formula, mixed.reference] at hh
  norm_num [cornerMaximum, massiveEnergy, U, D, K, B, A, dx, dy, mixed, witnessEvent,
    witnessTree, r, witnessRadii, RootedTree.pathRadius, RootedTree.pathSign,
    RootedTree.edges, Fin.sum_univ_succ, Matrix.cons_val] at hh

theorem independent_rejected :
    mixed.criterion witnessRadii (1/100) 0 1 ∧
    (1+1/100)*mixed.cross 0 1 <
      massiveMaximum
        { mixed.proxy witnessRadii 0 1 with
          a := witnessTree.coordinateRadius witnessRadii.rootX witnessRadii.x 2 }
        { mixed.endpoint witnessRadii 1 with
          a := witnessTree.coordinateRadius witnessRadii.rootX witnessRadii.x 3 } 1 0 := by
  refine ⟨one_percent _ _ (by decide), ?_⟩
  rw [mixed.reference]
  norm_num [massiveMaximum, angularUpper, cornerMaximum, massiveEnergy, D, K, B, dx, dy,
    TreeEvent.proxy, TreeEvent.endpoint, RootedTree.coordinateRadius, RootedTree.edges,
    RootedTree.pathRadius, RootedTree.pathSign, mixed, witnessEvent, witnessTree, witnessRadii,
    Matrix.cons_val, Finset.sum_insert, Fin.sum_univ_succ]

open ExtremaWitnesses

def common : MassiveTree (Fin 4) Bool :=
  ⟨⟨witnessTree, fun _ => 2, fun _ => 1, fun _ => 0, fun _ => 1⟩,
    fun _ => 1, fun _ => zero_lt_one, fun _ => zero_le_one⟩

def window : TreeRadii (Fin 4) Bool :=
  ⟨0,0,fun _ => 0,fun _ => 0,fun b => if b then Real.log 4 else Real.log 2⟩

def interior : TreeErrors (Fin 4) Bool :=
  ⟨0,0,fun _ => 0,fun _ => 0,fun _ => -Real.log 2⟩

theorem noncorner :
    window.Nonneg ∧ window.Admits interior ∧
    |interior.energy true| < window.energy true ∧
    common.changed interior false true = common.lower window false true ∧
    common.lower window false true = 2 ∧
    ∀ s t, common.lower window false true < common.corner window false true s t := by
  have h := witness_log_two_pos
  have h4 : 0 < Real.log 4 := Real.log_pos (by norm_num)
  have low : common.lower window false true = 2 := by
    rw [common.lower_formula]
    have he := massive_noncorner_minimum.2.2.2.2.2
    norm_num [massiveMinimum, axial, angularLower] at he
    norm_num [K,B,L,dx,dy,A,RootedTree.pathRadius,common,window]
    exact he
  rw [low]
  refine ⟨⟨le_rfl,le_rfl,fun _ => le_rfl,fun _ => le_rfl,?_⟩,
    ⟨by simp [interior,window],by simp [interior,window],fun _ => by simp [interior,window],
      fun _ => by simp [interior,window],?_⟩,?_,?_,rfl,?_⟩
  · intro i
    cases i <;> simp [window,h.le,h4.le]
  · intro i
    cases i <;> simp [interior,window,abs_of_pos h,witness_log_four_eq,h.le]
  · simp [interior,window,abs_of_pos h,witness_log_four_eq,h]
  · have eq := common.shared_group Finset.univ 2 (fun _ _ => rfl) interior false
      (Finset.mem_univ _) true (Finset.mem_univ _)
    rw [eq]
    norm_num [common,interior,Real.exp_ne_zero]
  · intro s t
    have hh := massive_corners_strictly_above_minimum
      (radiusSign s * Real.log 2) (radiusSign t * Real.log 4)
      (by cases s <;> simp [radiusSign]) (by cases t <;> simp [radiusSign])
    rw [massive_noncorner_minimum.2.2.2.2.2] at hh
    simpa [corner, K,B,U,dx,dy,A,RootedTree.pathRadius,common,window] using hh

/-- Three unit shells initially at rest. -/
def triangle : MassiveTree (Fin 4) (Fin 3) :=
  ⟨⟨witnessTree, ![0,1,2], fun _ => 0, fun _ => 0, fun _ => 1⟩,
    fun _ => 1, fun _ => zero_lt_one, fun _ => zero_le_one⟩

def spread : TreeErrors (Fin 4) (Fin 3) :=
  ⟨0,0,![0,1/5,-1/10,0],![0,0,17/100,0],fun _ => 0⟩

def triangleBox : TreeRadii (Fin 4) (Fin 3) :=
  ⟨0,0,fun _ => 1/5,fun _ => 1/5,fun _ => 0⟩

theorem spread_coordinates (i : Fin 3) :
    triangle.restored spread i =
      muMomentum 1 (![0,1/5,1/10] i) (![0,0,17/100] i) 1 := by
  fin_cases i <;>
    norm_num [restored, triangle, spread, TreeEvent.correctedX, TreeEvent.correctedY,
      RootedTree.restore, RootedTree.residual, RootedTree.edges, witnessTree,
      Matrix.cons_val, Finset.sum_insert]

set_option maxHeartbeats 1500000 in
theorem pair_not_subset :
    triangleBox.Admits spread ∧
    (∀ i j : Fin 3, i ≠ j →
      |invariantMassSq {i,j} (triangle.restored spread) - invariantMassSq {i,j} triangle.source| ≤
        (1/100)*invariantMassSq {i,j} triangle.source) ∧
    (1/100)*invariantMassSq Finset.univ triangle.source <
      |invariantMassSq Finset.univ (triangle.restored spread) -
        invariantMassSq Finset.univ triangle.source| := by
  refine ⟨⟨by simp [triangleBox,spread],by simp [triangleBox,spread],?_,?_,
    fun _ => by simp [triangleBox,spread]⟩,?_,?_⟩
  · intro v
    fin_cases v <;> norm_num [triangleBox,spread,Matrix.cons_val]
  · intro v
    fin_cases v <;> norm_num [triangleBox,spread,Matrix.cons_val]
  · intro i j h
    rw [invariantMassSq_pair _ _ _ h, invariantMassSq_pair _ _ _ h, spread_coordinates,
      spread_coordinates]
    fin_cases i <;> fin_cases j <;> first | contradiction |
      norm_num [minkowski,source,muMomentum,triangle,Matrix.cons_val]
  · simp only [invariantMassSq, totalMomentum, minkowski, spread_coordinates]
    norm_num [Fin.sum_univ_succ,source,muMomentum,triangle,Matrix.cons_val]

end
end PhysCompress.MassiveExamples
