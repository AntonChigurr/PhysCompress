module

public import PhysCompress.MassiveTreeGeometry

@[expose] public section

namespace PhysCompress.MassiveTree

noncomputable section

variable {V I : Type*} [Fintype V] [DecidableEq V] (P : MassiveTree V I)


def upper (r : TreeRadii V I) (i j : I) :=
  massiveMaximum (P.proxy r i j) (P.endpoint r j) (P.m i) (P.m j)

def lower (r : TreeRadii V I) (i j : I) :=
  massiveMinimum (P.proxy r i j) (P.endpoint r j) (P.m i) (P.m j)

def K (i j : I) := P.q i * P.q j
def B (i j : I) := P.μ i * P.q j / P.q i
def dx (i j : I) := |P.x (P.vertex i) - P.x (P.vertex j)|
def dy (i j : I) := |P.y (P.vertex i) - P.y (P.vertex j)|
def D (i j : I) := P.dx i j ^ 2 + P.dy i j ^ 2
def A (a : V → ℝ) (i j : I) := P.tree.pathRadius a (P.vertex i) (P.vertex j)
def U (r : TreeRadii V I) (i j : I) :=
  (P.dx i j + P.A r.x i j)^2 + (P.dy i j + P.A r.y i j)^2
def L (r : TreeRadii V I) (i j : I) :=
  (max 0 (P.dx i j - P.A r.x i j))^2 + (max 0 (P.dy i j - P.A r.y i j))^2

omit [Fintype V] [DecidableEq V] in
theorem reference (i j : I) : P.cross i j = P.K i j * P.D i j + P.B i j + P.B j i := by
  simp only [cross, source, mu_cross (P.hq i) (P.hq j), K, D, dx, dy, B, sq_abs]

theorem upper_formula (r : TreeRadii V I) (i j : I) :
    P.upper r i j = cornerMaximum (P.K i j) (P.B i j) (P.B j i)
      (P.U r i j) (r.energy i) (r.energy j) := by
  simp [upper, massiveMaximum, TreeEvent.proxy, TreeEvent.endpoint, angularUpper,
    U, K, B, dx, dy, A, P.mass_eq]

theorem lower_formula (r : TreeRadii V I) (i j : I) :
    P.lower r i j = boundaryMinimum (P.K i j) (P.B i j) (P.B j i)
      (P.L r i j) (r.energy i) (r.energy j) := by
  simp [lower, massiveMinimum, TreeEvent.proxy, TreeEvent.endpoint, angularLower,
    L, K, B, dx, dy, A, P.mass_eq]

theorem extrema [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    (i j : I) (hne : i ≠ j) :
    (∀ e, r.Admits e → P.lower r i j ≤ P.changed e i j ∧ P.changed e i j ≤ P.upper r i j) ∧
    (∃ e, r.Admits e ∧ P.changed e i j = P.upper r i j) ∧
    (∃ e, r.Admits e ∧ P.changed e i j = P.lower r i j) := by
  have hp : (P.proxy r i j).Valid :=
    ⟨P.hq i, hr.2.2.2.2 i, P.tree.pathRadius_nonneg _ hr.2.2.1 _ _,
     P.tree.pathRadius_nonneg _ hr.2.2.2.1 _ _⟩
  have ht : (P.endpoint r j).Valid := ⟨P.hq j, hr.2.2.2.2 j, le_rfl, le_rfl⟩
  obtain ⟨bounds, ⟨a,b,ha,hb,_,_,hi⟩, ⟨c,d,hc,hd,_,lo⟩⟩ :=
    massive_physical_extrema _ _ (P.m i) (P.m j) hp ht
  obtain ⟨e,he,_,_,_,_,heq⟩ := P.backward_simulation r hr i j hne a b ha hb
  obtain ⟨f,hf,_,_,_,_,hfq⟩ := P.backward_simulation r hr i j hne c d hc hd
  refine ⟨?_, ⟨e,he,heq.trans hi⟩, ⟨f,hf,hfq.trans lo⟩⟩
  intro g hg
  obtain ⟨u,v,hu,hv,h⟩ := P.forward_simulation r hr g hg i j
  rw [h]
  exact bounds u v hu hv

def criterion (r : TreeRadii V I) (ε : ℝ) (i j : I) : Prop :=
  P.upper r i j ≤ (1+ε)*P.cross i j ∧ (1-ε)*P.cross i j ≤ P.lower r i j

theorem robust_iff [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    {ε : ℝ} (_hε : 0 ≤ ε) (i j : I) (hne : i ≠ j) :
    (∀ e, r.Admits e → |P.changed e i j - P.cross i j| ≤ ε*P.cross i j) ↔
    P.criterion r ε i j := by
  obtain ⟨bounds, ⟨e,he,hi⟩, ⟨f,hf,lo⟩⟩ := P.extrema r hr i j hne
  constructor
  · intro h
    constructor <;> linarith only [hi,lo,(abs_le.mp (h e he)).2,(abs_le.mp (h f hf)).1]
  · rintro ⟨a,b⟩ g hg
    exact abs_le.mpr ⟨by linarith only [b,(bounds g hg).1], by linarith only [a,(bounds g hg).2]⟩

theorem zero_iff [DecidableEq I] (r : TreeRadii V I) (hr : r.Nonneg)
    {ε : ℝ} (hε : 0 ≤ ε) (i j : I) (hne : i ≠ j) (hz : P.cross i j = 0) :
    P.criterion r ε i j ↔ ∀ e, r.Admits e → P.changed e i j = 0 := by
  rw [← P.robust_iff r hr hε i j hne]
  simp [hz]

end
end PhysCompress.MassiveTree
