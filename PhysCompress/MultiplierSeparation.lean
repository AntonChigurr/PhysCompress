module

public import PhysCompress.UniqueOptimum
public import Mathlib.Analysis.LocallyConvex.Separation

@[expose] public section

open Set Filter
open scoped BigOperators Topology

namespace PhysCompress

noncomputable section

theorem coordinate_linear_eval {κ : Type*} [Fintype κ] [DecidableEq κ]
    (f : (κ → ℝ) →L[ℝ] ℝ) (y : κ → ℝ) :
    f y = ∑ k, f (Pi.single k 1) * y k := by
  have h : (∑ k : κ, y k • Pi.single k (1 : ℝ)) = y := by
    funext j
    simp [Finset.sum_apply, Pi.single_apply, mul_ite]
  conv_lhs => rw [← h]
  rw [map_sum]
  apply Finset.sum_congr rfl
  intro k _
  rw [map_smul, smul_eq_mul, mul_comm]

theorem nonnegative_separator_coefficient {κ : Type*} [DecidableEq κ]
    (f : (κ → ℝ) →L[ℝ] ℝ) (s : Set (κ → ℝ)) (y : κ → ℝ) (hy : y ∈ s) (k : κ)
    (hpos : ∀ v ∈ s, 0 < f v) (hray : ∀ t : ℝ, 0 ≤ t → y + t • Pi.single k 1 ∈ s) :
    0 ≤ f (Pi.single k 1) := by
  by_contra! h
  let t := (f y + 1) / (-f (Pi.single k 1))
  have ht : 0 ≤ t := div_nonneg (by linarith [hpos y hy]) (by linarith)
  have hp := hpos _ (hray t ht)
  rw [map_add, map_smul, smul_eq_mul] at hp
  have ht' := (div_mul_cancel₀ (f y + 1) (neg_ne_zero.mpr h.ne))
  change t * (-f (Pi.single k 1)) = f y + 1 at ht'
  linarith only [hp, ht']

theorem separated_boundary_nonnegative {κ : Type*}
    (f : (κ → ℝ) →L[ℝ] ℝ) (s : Set (κ → ℝ)) (y : κ → ℝ)
    (hpos : ∀ v ∈ s, 0 < f v) (hnear : ∀ t : ℝ, 0 < t → y + (fun _ => t) ∈ s) :
    0 ≤ f y := by
  by_contra! hy
  let g : ℝ → ℝ := fun t => f (y + fun _ => t)
  have hc : Continuous g := f.continuous.comp
    (continuous_const.add (continuous_pi fun _ => continuous_id))
  have hg0 : g 0 = f y := by
    change f (y + 0) = f y
    rw [add_zero]
  have hneg : ∀ᶠ t in 𝓝 (0 : ℝ), g t < 0 :=
    hc.continuousAt (Iio_mem_nhds (by simpa only [hg0] using hy))
  obtain ⟨r,hr,hh⟩ := Metric.eventually_nhds_iff.mp hneg
  have hn := hh (show dist (r/2) (0 : ℝ) < r by
    rw [Real.dist_eq, sub_zero, abs_of_pos (by positivity)]
    linarith)
  exact (not_lt_of_ge (hpos _ (hnear (r/2) (by positivity))).le) hn

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

theorem slater_multipliers (p : ι → NominalParticle) (ε : ℝ) (cap z : LogAllocation ι)
    (hz : IsLogMax p ε cap z) (hsl : ∃ x, ∀ c, constraintValue p ε cap c x < 0) :
    ∃ mult : OptConstraint ι → ℝ, (∀ c, 0 ≤ mult c) ∧
      ∀ x, logObjective x - (∑ c, mult c * constraintValue p ε cap c x) ≤ logObjective z := by
  classical
  let C := OptConstraint ι
  let v : LogAllocation ι → Option C → ℝ := fun x k => match k with
    | none => logObjective z - logObjective x
    | some c => constraintValue p ε cap c x
  let G : Set (Option C → ℝ) := {y | ∃ x, ∀ k, v x k < y k}
  have hgcv : Convex ℝ G := by
    intro y hy w hw a b ha hb hab
    obtain ⟨x,hx⟩ := hy
    obtain ⟨t,ht⟩ := hw
    refine ⟨a • x + b • t, fun k => ?_⟩
    have hc : v (a • x+b • t) k ≤ a * v x k + b * v t k := by
      cases k with
      | none =>
        change logObjective z - logObjective (a • x+b • t) ≤
          a * (logObjective z - logObjective x) + b * (logObjective z - logObjective t)
        rw [logObjective_blend]
        linarith only [congrArg (fun r => r * logObjective z) hab]
      | some c => exact (constraint_convex p ε cap c).2 (mem_univ _) (mem_univ _) ha hb hab
    apply hc.trans_lt
    change _ < a * y k + b * w k
    rcases lt_or_eq_of_le ha with h | h
    · exact add_lt_add_of_lt_of_le (mul_lt_mul_of_pos_left (hx k) h)
        (mul_le_mul_of_nonneg_left (ht k).le hb)
    · have hh : 0 < b := by linarith
      exact add_lt_add_of_le_of_lt (mul_le_mul_of_nonneg_left (hx k).le ha)
        (mul_lt_mul_of_pos_left (ht k) hh)
  have hgo : IsOpen G := by
    have h : G = ⋃ x : LogAllocation ι, ⋂ k : Option C, {y | v x k < y k} := by
      ext y
      simp [G]
    rw [h]
    apply isOpen_iUnion
    intro x
    exact isOpen_iInter_of_finite fun k => isOpen_lt continuous_const (continuous_apply k)
  have hg0 : (0 : Option C → ℝ) ∉ G := by
    rintro ⟨x,hx⟩
    have hf := (feasible_iff_constraints p ε cap x).mpr (fun c => (hx (some c)).le)
    have ho := hz.2 x hf
    have hp : logObjective z - logObjective x < 0 := hx none
    linarith
  obtain ⟨f,hsep⟩ := geometric_hahn_banach_point_open hgcv hgo hg0
  have hpos (y) (hy : y ∈ G) : 0 < f y := by simpa using hsep y hy
  let a := fun k : Option C => f (Pi.single k 1)
  let y : Option C → ℝ := fun k => v z k + 1
  have hy : y ∈ G := ⟨z,fun _ => lt_add_one _⟩
  have ha (k : Option C) : 0 ≤ a k := by
    apply nonnegative_separator_coefficient f G y hy k hpos
    intro t ht
    refine ⟨z,fun j => ?_⟩
    change v z j < v z j + 1 + t * Pi.single (M := fun _ : Option C => ℝ) k 1 j
    have hh : 0 ≤ Pi.single (M := fun _ : Option C => ℝ) k 1 j := by
      by_cases h : j = k <;> simp [h]
    linarith only [mul_nonneg ht hh]
  have hα : 0 < a none := by
    by_contra! hh
    have ha0 := le_antisymm hh (ha none)
    obtain ⟨x,hx⟩ := hsl
    let w : Option C → ℝ := fun k => match k with
      | none => v x none + 1
      | some c => v x (some c) / 2
    have hw : w ∈ G := by
      refine ⟨x,fun k => ?_⟩
      cases k with
      | none => exact lt_add_one _
      | some c =>
        change constraintValue p ε cap c x < constraintValue p ε cap c x / 2
        linarith [hx c]
    have hp := hpos w hw
    rw [coordinate_linear_eval, Fintype.sum_option] at hp
    change 0 < a none * w none + ∑ c : C, a (some c) * w (some c) at hp
    rw [ha0,zero_mul,zero_add] at hp
    exact (not_lt_of_ge (Finset.sum_nonpos fun c _ =>
      mul_nonpos_of_nonneg_of_nonpos (ha (some c)) (by
        change constraintValue p ε cap c x / 2 ≤ 0
        linarith [hx c]))) hp
  let mult := fun c : C => a (some c) / a none
  refine ⟨mult,fun c => div_nonneg (ha (some c)) hα.le,fun x => ?_⟩
  have hn := separated_boundary_nonnegative f G (v x) hpos (fun t ht =>
    ⟨x,fun k => by change v x k < v x k + t; linarith⟩)
  rw [coordinate_linear_eval, Fintype.sum_option] at hn
  change 0 ≤ a none * (logObjective z - logObjective x) +
    ∑ c : C, a (some c) * constraintValue p ε cap c x at hn
  have hd : a none * (∑ c : C, mult c * constraintValue p ε cap c x) =
      ∑ c : C, a (some c) * constraintValue p ε cap c x := by
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro c _
    rw [← mul_assoc,mul_comm (a none),div_mul_cancel₀ _ hα.ne']
  rw [← hd, ← mul_add] at hn
  have h := nonneg_of_mul_nonneg_right hn hα
  linarith only [h]

end
end PhysCompress
