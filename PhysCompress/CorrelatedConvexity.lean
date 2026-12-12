module

public import PhysCompress.SharedDirections
public import PhysCompress.LogSumExp

@[expose] public section

open Set

namespace PhysCompress

noncomputable section

variable {K E : Type*} [Fintype K] [AddCommGroup E] [Module ℝ E]

theorem two_square_log_convex (c : Bool → K → ℝ) (A : Bool → K → E → ℝ)
    (hc : ∀ b k, 0 ≤ c b k) (hp : ∃ b k, 0 < c b k)
    (hA : ∀ b k, PreservesBlend (A b k)) :
    ConvexOn ℝ univ (fun z => Real.log
      ((∑ k, c false k * Real.exp (A false k z)) ^ 2 +
       (∑ k, c true k * Real.exp (A true k z)) ^ 2)) := by
  classical
  let W (m : Bool × K × K) := c m.1 m.2.1 * c m.1 m.2.2
  let B (m : Bool × K × K) (z : E) := A m.1 m.2.1 z + A m.1 m.2.2 z
  obtain ⟨b,k,hk⟩ := hp
  have h := finite_log_sum_exp_convex Finset.univ W B
    (fun m _ => mul_nonneg (hc _ _) (hc _ _))
    ⟨(b,k,k), Finset.mem_univ _, mul_pos hk hk⟩
    (fun m _ => (hA _ _).add (hA _ _))
  have expand (z : E) (b : Bool) :
      (∑ m : K × K, (c b m.1 * c b m.2) * Real.exp (A b m.1 z + A b m.2 z)) =
        (∑ k, c b k * Real.exp (A b k z)) ^ 2 := by
    rw [Fintype.sum_prod_type, pow_two, Finset.sum_mul]
    apply Finset.sum_congr rfl
    intro i _
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro j _
    rw [Real.exp_add]
    ring
  have eq (z : E) :
      (∑ m, W m * Real.exp (B m z)) =
        (∑ k, c false k * Real.exp (A false k z)) ^ 2 +
          (∑ k, c true k * Real.exp (A true k z)) ^ 2 := by
    rw [Fintype.sum_prod_type, Fintype.sum_bool]
    exact (congrArg₂ (· + ·) (expand z true) (expand z false)).trans (add_comm _ _)
  simpa only [eq] using h

namespace TreeEvent

variable {V I : Type*} [Fintype V] [DecidableEq V] (P : TreeEvent V I)

abbrev Parameter (V I : Type*) := (Bool × Option V) ⊕ I

def selectedRadius (enabled : Bool) (t : ℝ) : ℝ := if enabled then Real.exp t else 0

def logRadii (active : Parameter V I → Bool) (z : Parameter V I → ℝ) : TreeRadii V I :=
  ⟨selectedRadius (active (.inl (false, none))) (z (.inl (false, none))),
   selectedRadius (active (.inl (true, none))) (z (.inl (true, none))),
   fun v => selectedRadius (active (.inl (false, some v))) (z (.inl (false, some v))),
   fun v => selectedRadius (active (.inl (true, some v))) (z (.inl (true, some v))),
   fun i => selectedRadius (active (.inr i)) (z (.inr i))⟩

omit [Fintype V] [DecidableEq V] in
theorem selectedRadius_convex (k : Parameter V I) (enabled : Bool) :
    ConvexOn ℝ univ (fun z : Parameter V I → ℝ => selectedRadius enabled (z k)) := by
  cases enabled
  · exact convexOn_const 0 convex_univ
  · exact (show PreservesBlend (fun z : Parameter V I → ℝ => z k) from
      fun _ _ _ _ _ => rfl).exp_convex

def pathWeight (active : Parameter V I → Bool) (i j : I) (b : Bool) :
    Option V → ℝ
  | none => if b then |P.y (P.vertex i) - P.y (P.vertex j)|
            else |P.x (P.vertex i) - P.x (P.vertex j)|
  | some v => if active (.inl (b, some v)) then |P.tree.pathSign (P.vertex i) (P.vertex j) v| else 0

def pathRate (b : Bool) (v : Option V) (z : Parameter V I → ℝ) : ℝ :=
  match v with
  | none => 0
  | some v => z (.inl (b, some v))

theorem path_square_convex (active : Parameter V I → Bool) (i j : I)
    (h : 0 < referenceAngular (P.proxy (logRadii active (fun _ => 0)) i j)
      (P.endpoint (logRadii active (fun _ => 0)) j)) :
    ConvexOn ℝ univ (fun z => Real.log
      (angularUpper (P.proxy (logRadii active z) i j) (P.endpoint (logRadii active z) j))) := by
  classical
  have hn (b : Bool) (k : Option V) : 0 ≤ P.pathWeight active i j b k := by
    cases k <;> simp only [pathWeight] <;> split <;> positivity
  have hp : ∃ b k, 0 < P.pathWeight active i j b k := by
    by_cases hx : P.x (P.vertex i) - P.x (P.vertex j) = 0
    · refine ⟨true, none, ?_⟩
      rw [reference_angular_formula] at h
      simp only [proxy, endpoint, hx, abs_zero, zero_pow (by decide : 2 ≠ 0), zero_add] at h
      exact abs_pos.mpr (fun hy => by simp [hy] at h)
    · exact ⟨false, none, abs_pos.mpr hx⟩
  have hf (b : Bool) (k : Option V) : PreservesBlend (pathRate b k : (Parameter V I → ℝ) → ℝ) := by
    cases k
    · exact blend_const 0
    · intro x y a c _; rfl
  have hcv := two_square_log_convex _ _ hn hp hf
  have expand (b : Bool) (z : Parameter V I → ℝ) :
      (∑ k, P.pathWeight active i j b k * Real.exp (pathRate b k z)) =
        P.pathWeight active i j b none + ∑ v : V,
          |P.tree.pathSign (P.vertex i) (P.vertex j) v| *
            selectedRadius (active (.inl (b, some v))) (z (.inl (b, some v))) := by
    rw [Fintype.sum_option]
    simp only [pathRate, Real.exp_zero, mul_one]
    congr 1
    apply Finset.sum_congr rfl
    intro v _
    cases ha : active (.inl (b, some v)) <;> simp [pathWeight, selectedRadius, ha]
  simp only [expand] at hcv
  simpa [pathWeight, angularUpper, proxy, endpoint, RootedTree.pathRadius, logRadii] using hcv

def logPair (active : Parameter V I → Bool) (i j : I) (z : Parameter V I → ℝ) : ℝ :=
  (logRadii active z).energy i + (logRadii active z).energy j +
    Real.log (angularUpper (P.proxy (logRadii active z) i j) (P.endpoint (logRadii active z) j))

theorem logPair_convex (active : Parameter V I → Bool) (i j : I)
    (h : 0 < referenceAngular (P.proxy (logRadii active (fun _ => 0)) i j)
      (P.endpoint (logRadii active (fun _ => 0)) j)) :
    ConvexOn ℝ univ (P.logPair active i j) :=
  ((selectedRadius_convex (.inr i) _).add (selectedRadius_convex (.inr j) _)).add
    (P.path_square_convex active i j h)

theorem selectedRadius_nonneg (b : Bool) (z : ℝ) : 0 ≤ selectedRadius b z := by
  cases b <;> simp [selectedRadius, (Real.exp_pos _).le]

theorem logPair_criterion (active : Parameter V I → Bool) (i j : I)
    (z : Parameter V I → ℝ) (ε : ℝ) (hε : 0 < 1 + ε)
    (hD : 0 < referenceAngular (P.proxy (logRadii active z) i j)
      (P.endpoint (logRadii active z) j)) :
    P.logPair active i j z ≤ Real.log ((1 + ε) *
      referenceAngular (P.proxy (logRadii active z) i j) (P.endpoint (logRadii active z) j)) ↔
      P.criterion (logRadii active z) ε i j := by
  let r := logRadii active z
  let p := P.proxy r i j
  let t := P.endpoint r j
  have hx : 0 ≤ p.a := P.tree.pathRadius_nonneg _ (fun _ => selectedRadius_nonneg _ _) _ _
  have hy : 0 ≤ p.b := P.tree.pathRadius_nonneg _ (fun _ => selectedRadius_nonneg _ _) _ _
  have hA : 0 < angularUpper p t := by
    have hd := hD
    change 0 < referenceAngular p t at hd
    rw [reference_angular_formula] at hd
    refine hd.trans_le ?_
    unfold angularUpper
    change _ ≤ (|p.x - t.x| + (p.a + 0)) ^ 2 + (|p.y - t.y| + (p.b + 0)) ^ 2
    exact add_le_add (pow_le_pow_left₀ (abs_nonneg _) (by linarith) _)
      (pow_le_pow_left₀ (abs_nonneg _) (by linarith) _)
  change r.energy i + r.energy j + Real.log (angularUpper p t) ≤ _ ↔
    Real.exp (r.energy i + r.energy j) * angularUpper p t ≤ _
  have hE := Real.exp_pos (r.energy i + r.energy j)
  rw [← Real.log_exp (r.energy i + r.energy j), ← Real.log_mul hE.ne' hA.ne']
  rw [Real.log_exp, Real.log_le_log_iff (mul_pos hE hA) (mul_pos hε hD)]

def coordinateLog (active : Parameter V I → Bool) (b : Bool) (v : V)
    (z : Parameter V I → ℝ) : ℝ :=
  selectedRadius (active (.inl (b, none))) (z (.inl (b, none))) +
    ∑ k ∈ P.tree.edges v, selectedRadius (active (.inl (b, some k))) (z (.inl (b, some k)))

omit [Fintype V] in
theorem coordinateLog_radius (active : Parameter V I → Bool) (b : Bool) (v : V)
    (z : Parameter V I → ℝ) :
    P.coordinateLog active b v z =
      if b then P.tree.coordinateRadius (logRadii active z).rootY (logRadii active z).y v
      else P.tree.coordinateRadius (logRadii active z).rootX (logRadii active z).x v := by
  cases b <;> rfl

omit [Fintype V] in
theorem coordinateLog_convex (active : Parameter V I → Bool) (b : Bool) (v : V) :
    ConvexOn ℝ univ (P.coordinateLog active b v) := by
  have hs : ConvexOn ℝ univ (fun z : Parameter V I → ℝ => ∑ k ∈ P.tree.edges v,
      selectedRadius (active (.inl (b, some k))) (z (.inl (b, some k)))) := by
    refine ⟨convex_univ, ?_⟩
    intro x hx y hy a c ha hc hab
    simp only [smul_eq_mul, Finset.mul_sum, ← Finset.sum_add_distrib]
    exact Finset.sum_le_sum fun k _ => (selectedRadius_convex (.inl (b, some k)) _).2 hx hy ha hc hab
  exact (selectedRadius_convex (.inl (b, none)) _).add hs

def fixedTreeFeasible (active : Parameter V I → Bool) (pairs : Set (I × I))
    (threshold : I → I → ℝ) (cap : Bool → V → ℝ) (energyCap : I → ℝ) :
    Set (Parameter V I → ℝ) :=
  {z | (∀ ij ∈ pairs, P.logPair active ij.1 ij.2 z ≤ threshold ij.1 ij.2) ∧
    (∀ b v, P.coordinateLog active b v z ≤ cap b v) ∧
    (∀ i, (logRadii active z).energy i ≤ energyCap i)}

theorem fixedTreeFeasible_convex (active : Parameter V I → Bool) (pairs : Set (I × I))
    (threshold : I → I → ℝ) (cap : Bool → V → ℝ) (energyCap : I → ℝ)
    (h : ∀ ij ∈ pairs, 0 < referenceAngular (P.proxy (logRadii active (fun _ => 0)) ij.1 ij.2)
      (P.endpoint (logRadii active (fun _ => 0)) ij.2)) :
    Convex ℝ (P.fixedTreeFeasible active pairs threshold cap energyCap) := by
  intro x hx y hy a b ha hb hab
  have preserve (f : (Parameter V I → ℝ) → ℝ) (hf : ConvexOn ℝ univ f) (d : ℝ)
      (hx : f x ≤ d) (hy : f y ≤ d) : f (a • x + b • y) ≤ d := by
    apply (hf.2 (mem_univ _) (mem_univ _) ha hb hab).trans
    simp only [smul_eq_mul]
    simpa [← add_mul, hab] using add_le_add
      (mul_le_mul_of_nonneg_left hx ha) (mul_le_mul_of_nonneg_left hy hb)
  exact ⟨fun ij hi => preserve _ (P.logPair_convex active ij.1 ij.2 (h ij hi)) _
      (hx.1 ij hi) (hy.1 ij hi),
    fun k v => preserve _ (P.coordinateLog_convex active k v) _ (hx.2.1 k v) (hy.2.1 k v),
    fun i => preserve _ (selectedRadius_convex (.inr i) _) _ (hx.2.2 i) (hy.2.2 i)⟩

end TreeEvent
end
end PhysCompress
