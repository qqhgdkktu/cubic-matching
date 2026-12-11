import Cut
import Reduction

/-!
The induction on marked edges. A Derivation is a tree of numerical data
of the graph reductions, not a proof of the existence of these data for an
arbitrary graph. The graph-to-tree construction is supplied by the paper.
-/
namespace Kernel

inductive Unmarked where
  | none       -- all edges marked
  | one        -- a nonempty matching
  | two        -- covered by two matchings, but not one
  | other
  deriving DecidableEq

structure State where
  n : Nat      -- order
  s : Nat      -- number of marked edges
  m : Nat      -- maximum size of a removable matching among marked edges
  u : Unmarked

def Extra (p : State) : Prop :=
  6 ≤ p.n ∧ (p.u = .one ∨ p.u = .two)

def Bound (p : State) : Prop :=
  (0 < p.s → p.s + 1 ≤ 4*p.m) ∧ (Extra p → p.s + 2 ≤ 4*p.m)

/-- One shore before capping. 'marked' includes internal edges only. -/
structure Shore (p : State) where
  r : Nat
  inside : Nat
  marked : Nat
  size : 3 ≤ r
  odd : r % 2 = 1
  degree : 3*r = 2*inside + 3
  covered : Extra p → ∃ red blue : Nat,
    inside ≤ marked + red + blue ∧ 2*red ≤ r ∧ 2*blue ≤ r

theorem interior {p : State} (h : Extra p) (a : Shore p) : 0 < a.marked := by
  obtain ⟨red, blue, cover, hr, hb⟩ := a.covered h
  exact Cut.shore _ _ _ red blue a.size a.odd a.degree cover hr hb

/-- Two capped graphs. The table entries refer to internal matchings,
    with one specified cap edge forced, or no cap edge selected. -/
structure Split (p a b : State) where
  l : Cut.Table
  r : Cut.Table
  w : Cut.Marks
  x : Shore p
  y : Shore p
  parent : p.s = x.marked + y.marked + Cut.count w
  first : a.s = x.marked + Cut.count (Cut.left l w)
  second : b.s = y.marked + Cut.count (Cut.right l w)
  optimumA : Cut.Opt l (Cut.left l w) a.m
  optimumB : Cut.Opt r (Cut.right l w) b.m
  gluing : Cut.Glue l r w p.m

theorem splitStep {p a b : State} (c : Split p a b) (ha : Bound a)
    (hb : Bound b) : Bound p := by
  have ht := Cut.transfer c.optimumA c.optimumB c.gluing
  have hc := Cut.partition c.l c.w
  have h₁ := c.first
  have h₂ := c.second
  have hp := c.parent
  have sa := ha.1
  have sb := hb.1
  constructor
  · intro hn
    omega
  · intro h
    have := interior h c.x
    have := interior h c.y
    omega

/-- Data for a single marked edge uv. l and r count the other marked
    edges at u and v. 'disjoint' records feasibility of an opposite pair
    when both sides have marks. 'preserve' records the old matching of
    unmarked edges and the two independent new shortcuts. -/
structure Move (p q : State) where
  l : Nat
  r : Nat
  order : 8 ≤ p.n
  smaller : q.n + 2 = p.n
  left : l ≤ 2
  right : r ≤ 2
  loss : p.s = q.s + 1 + l + r
  lift : q.m + 1 ≤ p.m
  boundary : p.u ≠ .none → l + r ≤ 3
  double : p.u = .two → l + r ≤ 2
  disjoint : 0 < l → 0 < r → 2 ≤ p.m
  preserve : p.u = .none ∨ p.u = .one → q.u = .one ∨ q.u = .two
  coverage : Extra p → p.n ≤ 2*p.s

theorem moveStep {p q : State} (c : Move p q) (ih : Bound q) : Bound p := by
  have hl := c.left
  have hr := c.right
  have hs := c.loss
  have hm := c.lift
  have hn := c.order
  have hd := c.smaller
  have strong (h : p.u = .none ∨ p.u = .one) : q.s + 2 ≤ 4*q.m :=
    ih.2 ⟨by omega, c.preserve h⟩
  have child := ih.1
  constructor
  · intro _
    by_cases h : p.u = .none
    · have := strong (.inl h)
      omega
    · have := c.boundary h
      by_cases last : q.s = 0 ∧ p.s = 4
      · obtain ⟨a, b⟩ := Reduction.four _ _ hl hr (by omega)
        have := c.disjoint a b
        omega
      · omega
  · intro h
    have := c.coverage h
    rcases h.2 with he | he
    · have := strong (.inr he)
      have := c.boundary (by simp [he])
      omega
    · have := c.double he
      omega

/-- A finite derivation. At small orders a partition into three
    admissible perfect matchings supplies 'colour'. At order six,
    three marked edges covering every vertex form a perfect matching. -/
inductive Derivation : State → Prop where
  | empty (p : State) (zero : p.s = 0) (plain : ¬Extra p) : Derivation p
  | base (p : State) (colour : p.s ≤ 3*p.m)
      (cover : Extra p → 3 ≤ p.s)
      (perfect : Extra p → p.s = 3 → 3 ≤ p.m) : Derivation p
  | cut (p a b : State) (c : Split p a b)
      (da : Derivation a) (db : Derivation b) : Derivation p
  | erase (p q : State) (c : Move p q) (dq : Derivation q) : Derivation p

theorem marked {p : State} (d : Derivation p) : Bound p := by
  induction d with
  | empty p h he =>
    constructor
    · omega
    · exact fun h => (he h).elim
  | base p hc hcov hp =>
    constructor
    · omega
    · intro h
      have := hcov h
      have := hp h
      omega
  | cut _ _ _ c _ _ ha hb => exact splitStep c ha hb
  | erase _ _ c _ ih => exact moveStep c ih

/-- 3/8 = 1/3 + 1/24. The second conjunct is the spanning bound.
    The input remains a derivation, not an arbitrary adjacency relation. -/
theorem problem52 (n m edges : Nat) (hn : 4 ≤ n) (degree : 2*edges = 3*n)
    (d : Derivation ⟨n, edges, m, .none⟩) :
    3*n + 2 ≤ 8*m ∧ 8*(edges - m) + 2 ≤ 9*n := by
  have h := (marked d).1
  simp only at h
  omega

/-- A single prescribed edge is left unmarked. The order-four case
    is handled by a perfect matching in the paper. -/
theorem avoidOne (n m edges : Nat) (hn : 6 ≤ n) (degree : 2*edges = 3*n)
    (d : Derivation ⟨n, edges-1, m, .one⟩) : 3*n + 2 ≤ 8*m := by
  have h := (marked d).2 ⟨hn, Or.inl rfl⟩
  simp only at h
  omega

#print axioms avoidOne
#print axioms interior
#print axioms splitStep
#print axioms moveStep
#print axioms marked
#print axioms problem52
end Kernel

#check Kernel.marked
#check Kernel.problem52
#check Kernel.avoidOne
