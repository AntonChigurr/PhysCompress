module

public import PhysCompress.Geometry

@[expose] public section

open scoped BigOperators

namespace PhysCompress

/-- Parent links strictly decrease rank. The stored path lists are determined by
the parent equations, with each edge indexed by its child. -/
structure RootedTree (V : Type*) where
  root : V
  parent : V → V
  rank : V → ℕ
  parent_root : parent root = root
  decreases : ∀ v, v ≠ root → rank (parent v) < rank v
  path : V → List V
  path_root : path root = []
  path_step : ∀ v, v ≠ root → path v = v :: path (parent v)

namespace RootedTree

variable {V : Type*} (T : RootedTree V)

theorem path_unique (p : V → List V) (h₀ : p T.root = [])
    (hs : ∀ v, v ≠ T.root → p v = v :: p (T.parent v)) (v : V) :
    p v = T.path v := by
  induction v using (measure T.rank).wf.induction with
  | h v ih =>
    by_cases hv : v = T.root
    · subst v
      rw [h₀, T.path_root]
    · rw [hs _ hv, T.path_step _ hv, ih _ (T.decreases _ hv)]

theorem fixed_parent_iff (v : V) : T.parent v = v ↔ v = T.root := by
  constructor
  · intro h
    by_contra hn
    simpa [h] using T.decreases v hn
  · rintro rfl
    exact T.parent_root

theorem rank_lt_of_path_mem (v e : V) (he : e ∈ T.path v) : T.rank e ≤ T.rank v := by
  induction v using (measure T.rank).wf.induction with
  | h v ih =>
    by_cases hv : v = T.root
    · simp [hv, T.path_root] at he
    · rw [T.path_step v hv, List.mem_cons] at he
      rcases he with rfl | he
      · exact le_rfl
      · exact (ih _ (T.decreases _ hv) he).trans (T.decreases _ hv).le

theorem path_nodup (v : V) : (T.path v).Nodup := by
  induction v using (measure T.rank).wf.induction with
  | h v ih =>
    by_cases hv : v = T.root
    · simp [hv, T.path_root]
    · rw [T.path_step v hv, List.nodup_cons]
      exact ⟨fun h => (not_le_of_gt (T.decreases _ hv)) (T.rank_lt_of_path_mem _ _ h),
        ih _ (T.decreases _ hv)⟩

theorem reaches_root (v : V) : ∃ n : ℕ, T.parent^[n] v = T.root := by
  induction v using (measure T.rank).wf.induction with
  | h v ih =>
    by_cases hv : v = T.root
    · exact ⟨0, hv⟩
    · obtain ⟨n, hn⟩ := ih _ (T.decreases _ hv)
      exact ⟨n + 1, by simpa [Function.iterate_succ_apply] using hn⟩

theorem parent_iterate_rank (n : ℕ) (v : V) : T.rank (T.parent^[n] v) ≤ T.rank v := by
  induction n generalizing v with
  | zero => exact le_rfl
  | succ n ih =>
    rw [Function.iterate_succ_apply]
    apply (ih _).trans
    by_cases hv : v = T.root
    · simp [hv, T.parent_root]
    · exact (T.decreases _ hv).le

theorem acyclic (v : V) (hv : v ≠ T.root) (n : ℕ) : T.parent^[n + 1] v ≠ v := by
  intro h
  rw [Function.iterate_succ_apply] at h
  have hr := (T.parent_iterate_rank n (T.parent v)).trans_lt (T.decreases v hv)
  rw [h] at hr
  exact (lt_irrefl _) hr

variable [DecidableEq V]

def edges (v : V) : Finset V := (T.path v).toFinset

noncomputable def residual (nominal : V → ℝ) (v : V) : ℝ :=
  nominal v - nominal (T.parent v)

noncomputable def restore (rootValue : ℝ) (res : V → ℝ) (v : V) : ℝ :=
  rootValue + ∑ e ∈ T.edges v, res e

theorem edges_step (v : V) (hv : v ≠ T.root) :
    T.edges v = insert v (T.edges (T.parent v)) ∧ v ∉ T.edges (T.parent v) := by
  have hn := T.path_nodup v
  rw [T.path_step v hv, List.nodup_cons] at hn
  exact ⟨by simp [edges, T.path_step v hv], by simpa [edges] using hn.1⟩

theorem restore_nominal (nominal : V → ℝ) (v : V) :
    T.restore (nominal T.root) (T.residual nominal) v = nominal v := by
  induction v using (measure T.rank).wf.induction with
  | h v ih =>
    by_cases hv : v = T.root
    · subst v
      simp [restore, edges, T.path_root]
    · obtain ⟨hs, hn⟩ := T.edges_step v hv
      have hp := ih _ (T.decreases _ hv)
      unfold restore at *
      rw [hs, Finset.sum_insert hn, residual]
      linarith

theorem coordinate_error (nominal : V → ℝ) (rootError : ℝ) (err : V → ℝ) (v : V) :
    T.restore (nominal T.root + rootError) (fun e => T.residual nominal e + err e) v -
      nominal v = rootError + ∑ e ∈ T.edges v, err e := by
  have h := T.restore_nominal nominal v
  simp only [restore, Finset.sum_add_distrib] at h ⊢
  linarith

variable [Fintype V]

noncomputable def pathSign (i j e : V) : ℝ :=
  (if e ∈ T.edges i then 1 else 0) - (if e ∈ T.edges j then 1 else 0)

noncomputable def pathError (i j : V) (err : V → ℝ) : ℝ :=
  ∑ e : V, T.pathSign i j e * err e

omit [Fintype V] in
theorem pathSign_shared (i j e : V) (hi : e ∈ T.edges i) (hj : e ∈ T.edges j) :
    T.pathSign i j e = 0 := by simp [pathSign, hi, hj]

omit [Fintype V] in
theorem pathSign_sq (i j e : V) : T.pathSign i j e ^ 2 = |T.pathSign i j e| := by
  by_cases hi : e ∈ T.edges i <;> by_cases hj : e ∈ T.edges j <;>
    norm_num [pathSign, hi, hj]

omit [Fintype V] in
theorem pathSign_abs_le (i j e : V) : |T.pathSign i j e| ≤ 1 := by
  by_cases hi : e ∈ T.edges i <;> by_cases hj : e ∈ T.edges j <;>
    norm_num [pathSign, hi, hj]

omit [Fintype V] in
theorem pathSign_support (i j e : V) :
    |T.pathSign i j e| = if e ∈ (T.edges i \ T.edges j) ∪ (T.edges j \ T.edges i)
      then 1 else 0 := by
  by_cases hi : e ∈ T.edges i <;> by_cases hj : e ∈ T.edges j <;>
    norm_num [pathSign, hi, hj]

theorem pair_error (nominal : V → ℝ) (rootError : ℝ) (err : V → ℝ) (i j : V) :
    let z := T.restore (nominal T.root + rootError) (fun e => T.residual nominal e + err e)
    (z i - z j) - (nominal i - nominal j) = T.pathError i j err := by
  dsimp only
  have hi := T.coordinate_error nominal rootError err i
  have hj := T.coordinate_error nominal rootError err j
  have hs (v : V) :
      (∑ e : V, (if e ∈ T.edges v then (1 : ℝ) else 0) * err e) =
        ∑ e ∈ T.edges v, err e := by
    simp only [ite_mul, one_mul, zero_mul, ← Finset.sum_filter, Finset.filter_mem_eq_inter,
      Finset.univ_inter]
  unfold pathError pathSign
  simp only [sub_mul, Finset.sum_sub_distrib, hs]
  linarith

end RootedTree
end PhysCompress
