module

public import PhysCompress.TreeGeometry
public import PhysCompress.Perturbations

@[expose] public section

open scoped BigOperators

namespace PhysCompress

noncomputable section

variable {V : Type*} [Fintype V] [DecidableEq V]

omit [DecidableEq V] in
/-- The image of a product of closed symmetric intervals under a signed sum. -/
theorem signed_box_image (s a : V → ℝ) (ha : ∀ v, 0 ≤ a v)
    (hs : ∀ v, s v ^ 2 = |s v|) (hunit : ∀ v, |s v| ≤ 1) (x : ℝ) :
    (∃ e : V → ℝ, (∀ v, |e v| ≤ a v) ∧ ∑ v, s v * e v = x) ↔
      |x| ≤ ∑ v, |s v| * a v := by
  constructor
  · rintro ⟨e, he, rfl⟩
    exact (Finset.abs_sum_le_sum_abs _ _).trans
      (Finset.sum_le_sum fun v _ => by
        rw [abs_mul]
        exact mul_le_mul_of_nonneg_left (he v) (abs_nonneg _))
  · intro hx
    let A := ∑ v, |s v| * a v
    have hA : 0 ≤ A := Finset.sum_nonneg fun v _ => mul_nonneg (abs_nonneg _) (ha v)
    by_cases hz : A = 0
    · rw [show (∑ v, |s v| * a v) = 0 from hz, abs_le] at hx
      have hzero : x = 0 := by linarith [hx.1, hx.2]
      exact ⟨fun _ => 0, by simpa using ha, by simp [hzero]⟩
    · have hpos : 0 < A := lt_of_le_of_ne hA (Ne.symm hz)
      have hb : |x / A| ≤ 1 := by
        rw [abs_div, abs_of_pos hpos]
        exact (div_le_one hpos).2 hx
      refine ⟨fun v => s v * a v * (x / A), ?_, ?_⟩
      · intro v
        rw [abs_mul, abs_mul, abs_of_nonneg (ha v)]
        calc
          |s v| * a v * |x / A| ≤ 1 * a v * 1 :=
            mul_le_mul (mul_le_mul_of_nonneg_right (hunit v) (ha v)) hb (abs_nonneg _)
              (mul_nonneg zero_le_one (ha v))
          _ = a v := by ring
      · calc
          (∑ v, s v * (s v * a v * (x / A))) = ∑ v, (|s v| * a v) * (x / A) := by
            apply Finset.sum_congr rfl
            intro v _
            rw [← hs]
            ring
          _ = x := by rw [← Finset.sum_mul]; change A * (x / A) = x; field_simp

namespace RootedTree

variable (T : RootedTree V)

def pathRadius (a : V → ℝ) (i j : V) : ℝ :=
  ∑ v, |T.pathSign i j v| * a v

theorem pathRadius_nonneg (a : V → ℝ) (ha : ∀ v, 0 ≤ a v) (i j : V) :
    0 ≤ T.pathRadius a i j := Finset.sum_nonneg fun v _ => mul_nonneg (abs_nonneg _) (ha v)

theorem path_image (a : V → ℝ) (ha : ∀ v, 0 ≤ a v) (i j : V) (x : ℝ) :
    (∃ e : V → ℝ, (∀ v, |e v| ≤ a v) ∧ T.pathError i j e = x) ↔
      |x| ≤ T.pathRadius a i j :=
  signed_box_image _ _ ha (T.pathSign_sq i j) (T.pathSign_abs_le i j) x

theorem axes_image (a b : V → ℝ) (ha : ∀ v, 0 ≤ a v) (hb : ∀ v, 0 ≤ b v)
    (i j : V) (x y : ℝ) :
    (∃ e f : V → ℝ, (∀ v, |e v| ≤ a v) ∧ (∀ v, |f v| ≤ b v) ∧
      T.pathError i j e = x ∧ T.pathError i j f = y) ↔
      |x| ≤ T.pathRadius a i j ∧ |y| ≤ T.pathRadius b i j := by
  constructor
  · rintro ⟨e, f, he, hf, hx, hy⟩
    exact ⟨(T.path_image a ha i j x).mp ⟨e, he, hx⟩,
      (T.path_image b hb i j y).mp ⟨f, hf, hy⟩⟩
  · rintro ⟨hx, hy⟩
    obtain ⟨e, he, hxe⟩ := (T.path_image a ha i j x).mpr hx
    obtain ⟨f, hf, hyf⟩ := (T.path_image b hb i j y).mpr hy
    exact ⟨e, f, he, hf, hxe, hyf⟩

theorem angular_attained (a b : V → ℝ) (ha : ∀ v, 0 ≤ a v) (hb : ∀ v, 0 ≤ b v)
    (i j : V) (dx dy : ℝ) (upper : Bool) :
    let A := T.pathRadius a i j
    let B := T.pathRadius b i j
    ∃ e f : V → ℝ, (∀ v, |e v| ≤ a v) ∧ (∀ v, |f v| ≤ b v) ∧
      (dx + T.pathError i j e) ^ 2 + (dy + T.pathError i j f) ^ 2 =
        if upper then (|dx| + A) ^ 2 + (|dy| + B) ^ 2
        else (max 0 (|dx| - A)) ^ 2 + (max 0 (|dy| - B)) ^ 2 := by
  have endpoint (h d : ℝ) (hn : 0 ≤ h) :
      ∃ x : ℝ, |x| ≤ h ∧ (d + x) ^ 2 =
        if upper then (|d| + h) ^ 2 else (max 0 (|d| - h)) ^ 2 := by
    cases upper
    · exact square_interval_min d h hn
    · exact square_interval_max d h hn
  obtain ⟨x, hx, hxq⟩ := endpoint _ dx (T.pathRadius_nonneg a ha i j)
  obtain ⟨y, hy, hyq⟩ := endpoint _ dy (T.pathRadius_nonneg b hb i j)
  obtain ⟨e, f, he, hf, hxe, hyf⟩ := (T.axes_image a b ha hb i j x y).mpr ⟨hx, hy⟩
  refine ⟨e, f, he, hf, ?_⟩
  rw [hxe, hyf, hxq, hyq]
  cases upper <;> rfl

def coordinateRadius (r : ℝ) (a : V → ℝ) (v : V) : ℝ :=
  r + ∑ e ∈ T.edges v, a e

omit [Fintype V] in
theorem coordinate_bound (nominal : V → ℝ) (r : ℝ) (a : V → ℝ) (v : V)
    (rootErr : ℝ) (err : V → ℝ) (hr : |rootErr| ≤ r) (he : ∀ e, |err e| ≤ a e) :
    |T.restore (nominal T.root + rootErr) (fun e => T.residual nominal e + err e) v -
      nominal v| ≤ T.coordinateRadius r a v := by
  rw [T.coordinate_error]
  exact (abs_add_le _ _).trans (add_le_add hr
    ((Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun e _ => he e)))

omit [Fintype V] in
theorem coordinate_attained (nominal : V → ℝ) (r : ℝ) (a : V → ℝ)
    (hr : 0 ≤ r) (ha : ∀ e, 0 ≤ a e) (v : V) :
    |r| ≤ r ∧ (∀ e, |a e| ≤ a e) ∧
    T.restore (nominal T.root + r) (fun e => T.residual nominal e + a e) v -
      nominal v = T.coordinateRadius r a v := by
  exact ⟨(abs_of_nonneg hr).le, fun e => (abs_of_nonneg (ha e)).le,
    T.coordinate_error nominal r a v⟩

omit [Fintype V] in
theorem coordinate_cap (nominal : V → ℝ) (r cap : ℝ) (a : V → ℝ) (v : V)
    (hcap : T.coordinateRadius r a v ≤ cap)
    (rootErr : ℝ) (err : V → ℝ) (hr : |rootErr| ≤ r) (he : ∀ e, |err e| ≤ a e) :
    |T.restore (nominal T.root + rootErr) (fun e => T.residual nominal e + err e) v -
      nominal v| ≤ cap := (T.coordinate_bound nominal r a v rootErr err hr he).trans hcap

theorem coordinate_image (nominal : V → ℝ) (r : ℝ) (a : V → ℝ) (v : V)
    (hr : 0 ≤ r) (ha : ∀ e, 0 ≤ a e) (x : ℝ) :
    (∃ rootErr : ℝ, ∃ err : V → ℝ, |rootErr| ≤ r ∧ (∀ e, |err e| ≤ a e) ∧
      T.restore (nominal T.root + rootErr) (fun e => T.residual nominal e + err e) v -
        nominal v = x) ↔ |x| ≤ T.coordinateRadius r a v := by
  constructor
  · rintro ⟨u, e, hu, he, rfl⟩
    exact T.coordinate_bound nominal r a v u e hu he
  · intro hx
    let s : Option V → ℝ := fun k => k.elim 1 (fun e => if e ∈ T.edges v then 1 else 0)
    let b : Option V → ℝ := fun k => k.elim r a
    have sum (f : Option V → ℝ) :
        (∑ k, s k * f k) = f none + ∑ e ∈ T.edges v, f (some e) := by
      rw [Fintype.sum_option]
      simp only [s, Option.elim_none, Option.elim_some, one_mul, ite_mul, zero_mul,
        ← Finset.sum_filter, Finset.filter_mem_eq_inter, Finset.univ_inter]
    have hs (k : Option V) : 0 ≤ s k := by
      cases k with
      | none => norm_num [s]
      | some k => by_cases hk : k ∈ T.edges v <;> simp [s, hk]
    have hB : (∑ k, |s k| * b k) = T.coordinateRadius r a v := by
      simp only [abs_of_nonneg (hs _), sum]
      rfl
    have hsq (k : Option V) : s k ^ 2 = |s k| := by
      cases k with
      | none => norm_num [s]
      | some k => by_cases hk : k ∈ T.edges v <;> norm_num [s, hk]
    have hu (k : Option V) : |s k| ≤ 1 := by
      cases k with
      | none => norm_num [s]
      | some k => by_cases hk : k ∈ T.edges v <;> norm_num [s, hk]
    obtain ⟨f, hf, hsum⟩ := (signed_box_image s b
      (fun k => by cases k; exact hr; exact ha _) hsq hu x).mpr (by rwa [hB])
    refine ⟨f none, fun e => f (some e), hf none, fun e => hf (some e), ?_⟩
    rw [T.coordinate_error, ← sum f]
    exact hsum

end RootedTree
end
end PhysCompress
