module

public import PhysCompress.OptimizationConstraints
public import Mathlib.LinearAlgebra.Dimension.Finite
public import Mathlib.LinearAlgebra.Dimension.Constructions

@[expose] public section

open scoped BigOperators

namespace PhysCompress

noncomputable section

theorem conic_caratheodory_finite {κ E : Type*} [Fintype κ] [DecidableEq κ]
    [AddCommGroup E] [Module ℝ E] [Module.Finite ℝ E]
    (v : κ → E) (w : κ → ℝ) (hw : ∀ i, 0 ≤ w i) :
    ∃ a : κ → ℝ, (∀ i, 0 ≤ a i) ∧ (∀ i, w i = 0 → a i = 0) ∧
      (∑ i, a i • v i) = (∑ i, w i • v i) ∧
      (Finset.univ.filter fun i => 0 < a i).card ≤ Module.finrank ℝ E := by
  classical
  let support := fun a : κ → ℝ => Finset.univ.filter fun i => 0 < a i
  let valid := fun a : κ → ℝ => (∀ i, 0 ≤ a i) ∧ (∀ i, w i = 0 → a i = 0) ∧
    (∑ i, a i • v i) = (∑ i, w i • v i)
  have hex : ∃ n : ℕ, ∃ a : κ → ℝ, valid a ∧ (support a).card = n :=
    ⟨(support w).card,w,⟨hw,fun _ h => h,rfl⟩,rfl⟩
  obtain ⟨a,ha,hmin⟩ := Nat.find_spec hex
  refine ⟨a,ha.1,ha.2.1,ha.2.2,?_⟩
  let s := support a
  change s.card ≤ _
  by_contra! hcard
  have hd : ¬ LinearIndependent ℝ (fun i : s => v i.val) := by
    intro hi
    have h := hi.fintype_card_le_finrank
    simp only [Fintype.card_coe] at h
    exact (not_le_of_gt hcard) h
  rw [Fintype.linearIndependent_iff] at hd
  push Not at hd
  obtain ⟨c,hc,k,hk⟩ := hd
  have hpos : ∃ b : s → ℝ, (∑ i, b i • v i.val) = 0 ∧ ∃ j, 0 < b j := by
    rcases lt_or_gt_of_ne hk with h | h
    · exact ⟨fun i => -c i, by simp only [neg_smul, Finset.sum_neg_distrib,hc,neg_zero], k, neg_pos.mpr h⟩
    · exact ⟨c,hc,k,h⟩
  obtain ⟨b,hb,j,hj⟩ := hpos
  let e : κ → ℝ := fun i => if h : i ∈ s then b ⟨i,h⟩ else 0
  have he0 (i) (hi : i ∉ s) : e i = 0 := dite_eq_right hi
  have he (i : s) : e i.val = b i := dite_eq_left i.property
  have has (i) (hi : i ∈ s) : 0 < a i := (Finset.mem_filter.mp hi).2
  have ha0 (i) (hi : i ∉ s) : a i = 0 :=
    le_antisymm (le_of_not_gt (fun hp => hi (Finset.mem_filter.mpr ⟨Finset.mem_univ _,hp⟩))) (ha.1 i)
  have heSum : (∑ i, e i • v i) = 0 := by
    rw [← Finset.sum_subset (Finset.subset_univ s) (fun i _ hi => by rw [he0 i hi,zero_smul])]
    rw [← Finset.sum_attach, ← Finset.univ_eq_attach]
    simpa only [he] using hb
  let T := (s.filter fun i => 0 < e i).image fun i => a i / e i
  have hT : T.Nonempty := by
    refine ⟨a j.val / e j.val, Finset.mem_image.mpr ⟨j.val, Finset.mem_filter.mpr ⟨j.property,?_⟩,rfl⟩⟩
    rwa [he]
  let t := T.min' hT
  obtain ⟨k₀,hk₀,ht⟩ := Finset.mem_image.mp (Finset.min'_mem T hT)
  change a k₀ / e k₀ = t at ht
  obtain ⟨hk₀s,hk₀e⟩ := Finset.mem_filter.mp hk₀
  have ht0 : 0 ≤ t := by rw [← ht]; exact div_nonneg (ha.1 _) hk₀e.le
  let a' := fun i => a i - t * e i
  have hp (i) : 0 ≤ a' i := by
    by_cases hi : 0 < e i
    · have hi' : i ∈ s := by by_contra hn; rw [he0 _ hn] at hi; exact (lt_irrefl 0) hi
      have hbnd := Finset.min'_le T _ (Finset.mem_image.mpr ⟨i,Finset.mem_filter.mpr ⟨hi',hi⟩,rfl⟩)
      exact sub_nonneg.mpr ((le_div_iff₀ hi).mp hbnd)
    · exact sub_nonneg.mpr ((mul_nonpos_of_nonneg_of_nonpos ht0 (le_of_not_gt hi)).trans (ha.1 i))
  have hv : valid a' := by
    refine ⟨hp,fun i hi => ?_,?_⟩
    · have hn : i ∉ s := fun hm => (has i hm).ne' (ha.2.1 i hi)
      simp [a',he0 _ hn,ha.2.1 i hi]
    · simp only [a',sub_smul,mul_smul,Finset.sum_sub_distrib,← Finset.smul_sum,heSum,smul_zero,sub_zero]
      exact ha.2.2
  have hks : a' k₀ = 0 := by
    change a k₀ - t * e k₀ = 0
    rw [← ht, div_mul_cancel₀ _ hk₀e.ne',sub_self]
  have hass : support a' ⊂ s := by
    apply lt_of_le_of_ne
    · intro i hi
      by_contra hn
      have hh := (Finset.mem_filter.mp hi).2
      change 0 < a' i at hh
      simp [a',he0 _ hn,ha0 _ hn] at hh
    · intro eq
      have hm : k₀ ∈ support a' := eq ▸ hk₀s
      have h := (Finset.mem_filter.mp hm).2
      rw [hks] at h
      exact (lt_irrefl 0) h
  have hsmall := Finset.card_lt_card hass
  exact (not_lt_of_ge (Nat.find_min' hex ⟨a',hv,rfl⟩)) (hmin ▸ hsmall)

end
end PhysCompress
