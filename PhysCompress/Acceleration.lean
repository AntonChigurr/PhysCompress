module

public import PhysCompress.Certificates

@[expose] public section

namespace PhysCompress.Acceleration

theorem certifiedBand (c l u d a b e : ℝ)
    (cl : l ≤ c) (cu : c ≤ u) (da : a ≤ d) (db : d ≤ b)
    (he : 0 ≤ e) (he' : e ≤ 1)
    (lo : (1-e)*u ≤ a) (hi : b ≤ (1+e)*l) :
    |d-c| ≤ e*c := by
  have h₁ := mul_le_mul_of_nonneg_left cu (sub_nonneg.mpr he')
  have h₂ := mul_le_mul_of_nonneg_left cl (show 0 ≤ 1+e by linarith)
  apply abs_le.mpr
  constructor <;> linarith

theorem exactFallback (certificate exact : Prop) (sound : certificate → exact) :
    (certificate ∨ (¬certificate ∧ exact)) ↔ exact := by
  tauto

theorem scaledComparison (a b c d : ℝ) (hb : 0 < b) (hd : 0 < d) :
    a/b ≤ c/d ↔ a*d ≤ c*b := by
  exact div_le_div_iff₀ hb hd

theorem unchangedPair {α β : Type} (f : α → α → β) {a b x y : α}
    (ha : a = x) (hb : b = y) : f a b = f x y := by
  rw [ha, hb]

theorem massAndPairs (m p q e : ℝ) (hm : 0 ≤ m) (he : 0 ≤ e)
    (hp : |q-p| ≤ e*p) : |(m+q)-(m+p)| ≤ e*(m+p) := by
  rw [add_sub_add_left_eq_sub]
  exact hp.trans (mul_le_mul_of_nonneg_left (le_add_of_nonneg_left hm) he)

end PhysCompress.Acceleration
