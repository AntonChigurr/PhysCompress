module

public import PhysCompress.MassSquaredGeometry

@[expose] public section
open scoped BigOperators
namespace PhysCompress.Signed
noncomputable section

variable {ι : Type*} [LinearOrder ι]

def pairs (s : Finset ι) := (s ×ˢ s).filter (fun a => a.1 < a.2)
def diag (p : ι → FourMomentum) (i : ι) := minkowski (p i) (p i)
def edge (p : ι → FourMomentum) (a : ι × ι) := 2 * gram p a

theorem expansion (s : Finset ι) (p : ι → FourMomentum) :
    invariantMassSq s p = (∑ i ∈ s, diag p i) + ∑ a ∈ pairs s, edge p a := by
  rw [invariantMassSq_expansion]
  let t := crossPairs s
  let f := fun a : ι × ι => a.1 < a.2
  have h : t.filter f = pairs s := by
    ext a
    simp [t, f, pairs, crossPairs]
    grind
  have h' : (∑ a ∈ t.filter (fun a => ¬ f a), gram p a) =
      ∑ a ∈ pairs s, gram p a := by
    apply Finset.sum_bij (fun a _ => a.swap)
    · intro a ha
      simp [t, f, pairs, crossPairs] at *
      grind
    · intro a _ b _ hab
      exact Prod.swap_injective hab
    · intro b hb
      refine ⟨b.swap, ?_, Prod.swap_swap b⟩
      simp [t, f, pairs, crossPairs] at *
      grind
    · intro a _
      simp [gram, minkowski, mul_comm]
  change (∑ i ∈ s, diag p i) + ∑ a ∈ t, gram p a = _
  rw [← Finset.sum_filter_add_sum_filter_not t f, h, h']
  simp only [edge, Finset.sum_add_distrib, two_mul]

theorem shell {q : ℝ} (h : q ≠ 0) (x y m : ℝ) :
    minkowski (muMomentum q x y m) (muMomentum q x y m) = m := by
  dsimp [minkowski, muMomentum]
  field_simp
  ring

theorem inverse (p : FourMomentum) (h : p.e+p.pz ≠ 0) :
    muMomentum (p.e+p.pz) (p.px/(p.e+p.pz)) (p.py/(p.e+p.pz)) (minkowski p p) = p := by
  cases p
  simp only at h
  unfold muMomentum minkowski
  congr 1 <;> dsimp <;> field_simp <;> ring

theorem cross {q r : ℝ} (h : q ≠ 0) (k : r ≠ 0) (x y m u v n : ℝ) :
    2*minkowski (muMomentum q x y m) (muMomentum r u v n) =
    q*r*((x-u)^2+(y-v)^2)+m*r/q+n*q/r := by
  dsimp [minkowski, muMomentum]
  field_simp
  ring

def budget (s : Finset ι) (d : ι → ℝ) (b : ι × ι → ℝ) :=
  (∑ i ∈ s, d i) + ∑ a ∈ pairs s, b a

theorem delta (s : Finset ι) (p q : ι → FourMomentum) :
    invariantMassSq s q - invariantMassSq s p =
    budget s (fun i => diag q i - diag p i) (fun a => edge q a - edge p a) := by
  rw [expansion, expansion]
  simp only [budget, Finset.sum_sub_distrib]
  ring

theorem absolute (s : Finset ι) (p q : ι → FourMomentum) :
    |invariantMassSq s q - invariantMassSq s p| ≤
    budget s (fun i => |diag q i - diag p i|) (fun a => |edge q a - edge p a|) := by
  rw [delta]
  unfold budget
  exact (abs_add_le _ _).trans (add_le_add (Finset.abs_sum_le_sum_abs _ _)
    (Finset.abs_sum_le_sum_abs _ _))

theorem bounded (s : Finset ι) (p q : ι → FourMomentum) (d : ι → ℝ) (b : ι × ι → ℝ)
    (hd : ∀ i ∈ s, |diag q i - diag p i| ≤ d i)
    (hb : ∀ a ∈ pairs s, |edge q a - edge p a| ≤ b a) :
    |invariantMassSq s q - invariantMassSq s p| ≤ budget s d b :=
  (absolute s p q).trans (add_le_add (Finset.sum_le_sum hd) (Finset.sum_le_sum hb))

theorem uniform (u : Finset ι) (p q : ι → FourMomentum) (d : ι → ℝ) (b : ι × ι → ℝ)
    (hd : ∀ i ∈ u, |diag q i - diag p i| ≤ d i)
    (hb : ∀ a ∈ pairs u, |edge q a - edge p a| ≤ b a) (s : Finset ι) (hs : s ⊆ u) :
    |invariantMassSq s q - invariantMassSq s p| ≤ budget u d b := by
  have ht : pairs s ⊆ pairs u := by
    intro a ha
    simp [pairs] at *
    exact ⟨⟨hs ha.1.1, hs ha.1.2⟩, ha.2⟩
  apply (bounded s p q d b (fun i h => hd i (hs h)) (fun a h => hb a (ht h))).trans
  exact add_le_add (Finset.sum_le_sum_of_subset_of_nonneg hs
    (fun i hi _ => (abs_nonneg _).trans (hd i hi)))
    (Finset.sum_le_sum_of_subset_of_nonneg ht (fun a ha _ => (abs_nonneg _).trans (hb a ha)))

def lower (l u : ℝ) := max 0 (max l (-u))

theorem lower_le {l a u : ℝ} (hl : l ≤ a) (hu : a ≤ u) : lower l u ≤ |a| :=
  max_le (abs_nonneg _) (max_le (hl.trans (le_abs_self a))
    ((neg_le_neg hu).trans (neg_le_abs a)))

theorem relative {l a u b z ε : ℝ} (hl : l ≤ a) (hu : a ≤ u) (he : 0 ≤ ε)
    (hz : |z-a| ≤ b) (hb : b ≤ ε * lower l u) : |z-a| ≤ ε * |a| :=
  hz.trans (hb.trans (mul_le_mul_of_nonneg_left (lower_le hl hu) he))

theorem zero (z ε : ℝ) : |z-0| ≤ ε * |(0:ℝ)| ↔ z = 0 := by simp

theorem zeroBudget {a z : ℝ} (h : |z-a| ≤ 0) : z = a := by simpa [sub_eq_zero] using h

theorem causal (u : Finset ι) (p q : ι → FourMomentum) (ε : ℝ) (he : 0 ≤ ε)
    (hp : ∀ i ∈ u, FutureCausal (p i)) (hm : ∀ i ∈ u, diag q i = diag p i)
    (hc : ∀ a ∈ crossPairs u, |gram q a - gram p a| ≤ ε * gram p a) :
    ∀ s ⊆ u, |invariantMassSq s q - invariantMassSq s p| ≤ ε * invariantMassSq s p :=
  massive_cross_constraints_sufficient u p q ε he hp hm hc

def change (p q : FourMomentum) : FourMomentum :=
  ⟨q.e-p.e, q.px-p.px, q.py-p.py, q.pz-p.pz⟩

theorem fixed (p q r : FourMomentum) :
    2*minkowski q r - 2*minkowski p r = 2*minkowski (change p q) r := by
  dsimp [change, minkowski]
  ring

theorem fixedBound (p q r : FourMomentum) :
    |2*minkowski q r - 2*minkowski p r| ≤
    2*(|q.e-p.e| * |r.e| + |q.px-p.px| * |r.px| + |q.py-p.py| * |r.py| + |q.pz-p.pz| * |r.pz|) := by
  rw [fixed, abs_mul, abs_of_pos (by norm_num : (0:ℝ)<2)]
  apply mul_le_mul_of_nonneg_left _ (by norm_num)
  dsimp [minkowski, change]
  simp only [← abs_mul]
  exact (abs_sub _ _).trans (add_le_add
    ((abs_sub _ _).trans (add_le_add (abs_sub _ _) le_rfl)) le_rfl)

theorem reserve (s : Finset ι) (p q : ι → FourMomentum) (ε : ℝ) (he : 0 ≤ ε)
    (hm : ∀ i ∈ s, diag q i = diag p i)
    (a : ι × ι → ℝ) (ha : (∑ k ∈ pairs s, a k) ≤ ε * ∑ i ∈ s, diag p i)
    (hc : ∀ k ∈ pairs s, |edge q k - edge p k| ≤ ε * edge p k + a k) :
    |invariantMassSq s q - invariantMassSq s p| ≤ ε * |invariantMassSq s p| := by
  apply le_trans _ (mul_le_mul_of_nonneg_left (le_abs_self _) he)
  have hd : (∑ i ∈ s, diag q i) = ∑ i ∈ s, diag p i := Finset.sum_congr rfl hm
  rw [expansion, expansion, hd, add_sub_add_left_eq_sub, mul_add]
  linarith [finite_sum_mixed (pairs s) (edge p) (edge q) a ε hc]

end
end PhysCompress.Signed
