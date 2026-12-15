import Cut

/-!
Numerical certificates for the isolated-edge potential.

An atom carries its own count p of isolated unmarked edges. A chain of
atoms carries their combined coverage in *half* units. A reduction may
use a chain only after accounting for the isolated edges of the reduced
graph. The graph arguments supplying the data, including disjointness
of the charged positions and identification of the end atoms, are in
the paper. No graph existence statement is implicit in this module.
-/

namespace Sharp

inductive Kind where
  | pure   -- empty or full marking
  | zero   -- mixed, type 0
  | one    -- mixed, type 1
  | two    -- mixed, type 2
  deriving DecidableEq

def Kind.bonus : Kind → Nat
  | .pure => 0
  | .zero => 3
  | .one => 5
  | .two => 6

structure Atom where
  s : Nat  -- marks
  m : Nat  -- optimum
  p : Nat  -- isolated unmarked edges

/-- Twice the charge of a cap is twice its number of unit charges
    plus its number of half charges. Missing caps use zero counts. -/
structure Cap (k : Kind) where
  units : Nat
  halves : Nat
  distinct : units + halves ≤ 3
  pure : k = .pure → units + halves = 0
  zero : k = .zero → units = 0
  one : k = .one → units ≤ 2

def Cap.load {k : Kind} (c : Cap k) : Nat := 2*c.units + c.halves

theorem capBound {k : Kind} (c : Cap k) : c.load ≤ k.bonus := by
  have positions := c.distinct
  have hp := c.pure
  have hz := c.zero
  have ho := c.one
  cases k <;> simp [Cap.load, Kind.bonus] at * <;> omega

/-- End labels on a single atom. For a single label we orient the
    uncharged side to the left. In type 0, each requested improvement
    requires a distinct unused position on the other cap. Two labels
    on one atom are used when both ends coincide. -/
inductive Ends {k : Kind} (l r : Cap k) : Nat → Nat → Prop where
  | none : Ends l r 0 0
  | single (i : Nat) (mixed : k ≠ .pure) (outer : l.load = 0)
      (limit : i ≤ 2) (free : k = .zero → r.units + r.halves + i ≤ 3) :
      Ends l r 1 i
  | both (i : Nat) (mixed : k ≠ .pure) (left : l.load = 0) (right : r.load = 0)
      (limit : i ≤ 4) (strong : k = .zero → i = 0) :
      Ends l r 2 i

theorem capSurplus {k : Kind} {l r : Cap k} {e i : Nat}
    (ends : Ends l r e i) :
    l.load + r.load + 3*e + i ≤ 2*k.bonus := by
  have hl := capBound l
  have hr := capBound r
  cases ends with
  | none => omega
  | single i mixed outer limit free =>
    have hz := r.zero
    cases k <;> simp [Kind.bonus, Cap.load] at * <;> omega
  | both i mixed left right limit strong =>
    cases k <;> simp [Kind.bonus] at * <;> omega

structure Chain where
  s : Nat
  m : Nat
  internal : Nat  -- sum of atom counts p
  units : Nat     -- total number of positions charged one unit
  halves : Nat    -- total number of positions charged half a unit
  ends : Nat   -- mixed ends used, including ends after discarding empty parts
  extra : Nat  -- sum of the improvements recorded by Ends

def Chain.cover (q : Chain) : Nat := 2*q.internal + 2*q.units + q.halves

/-- Each isolated edge is accounted for once. It survives, loses
    exactly one incident mark, loses several, crosses between parts,
    or is internal to an empty K₄. In the last three cases two
    half-charged positions are required. The graph proof supplies
    the partition and the disjoint positions. -/
def Accounts (q : Chain) (p : Nat) : Prop :=
  ∃ kept one several across exceptional : Nat,
    p = kept + one + several + across + exceptional ∧
    kept ≤ q.internal ∧ one ≤ q.units ∧
    2*(several + across + exceptional) ≤ q.halves

theorem coverage {q : Chain} {p : Nat} (h : Accounts q p) : 2*p ≤ q.cover := by
  obtain ⟨_, _, _, _, _, total, internal, units, halves⟩ := h
  unfold Chain.cover
  omega

def leaf (a : Atom) {k : Kind} (l r : Cap k) (e i : Nat) : Chain :=
  ⟨a.s, a.m, a.p, l.units + r.units, l.halves + r.halves, e, i⟩

def join (s m : Nat) (x y : Chain) : Chain :=
  ⟨s, m, x.internal + y.internal, x.units + y.units, x.halves + y.halves,
    x.ends + y.ends, x.extra + y.extra⟩

/-- The state tables and mark counts at an essential three-edge cut. -/
structure Split (s m : Nat) (x y : Chain) where
  l : Cut.Table
  r : Cut.Table
  w : Cut.Marks
  u : Nat
  v : Nat
  parent : s = u + v + Cut.count w
  first : x.s = u + Cut.count (Cut.left l w)
  second : y.s = v + Cut.count (Cut.right l w)
  optimumX : Cut.Opt l (Cut.left l w) x.m
  optimumY : Cut.Opt r (Cut.right l w) y.m
  gluing : Cut.Glue l r w m

/-- The second clause distinguishes pure atoms for the congruence
    needed when one edge is forbidden. -/
def AtomBound (a : Atom) (k : Kind) : Prop :=
  4*a.s + a.p + k.bonus ≤ 15*a.m ∧ (k = .pure → a.s % 3 = 0)

def ChainBound (q : Chain) : Prop :=
  8*q.s + q.cover + 3*q.ends + q.extra ≤ 30*q.m ∧
  (q.s % 3 ≠ 0 → 4*q.s + 3 ≤ 15*q.m)

theorem leafStep {a : Atom} {k : Kind} {l r : Cap k} {e i : Nat}
    (h : AtomBound a k) (ends : Ends l r e i) : ChainBound (leaf a l r e i) := by
  obtain ⟨ha, hp⟩ := h
  have load := capSurplus ends
  unfold Cap.load at load
  simp only [ChainBound, Chain.cover, leaf]
  constructor
  · omega
  · intro nonzero
    have mixed : k ≠ .pure := fun he => nonzero (hp he)
    cases k <;> simp [Kind.bonus] at * <;> omega

theorem splitStep {s m : Nat} {x y : Chain} (c : Split s m x y)
    (hx : ChainBound x) (hy : ChainBound y) : ChainBound (join s m x y) := by
  have marks : s = x.s + y.s := by
    have := Cut.partition c.l c.w
    have := c.first
    have := c.second
    have := c.parent
    omega
  have size := Cut.transfer c.optimumX c.optimumY c.gluing
  obtain ⟨ax, bx⟩ := hx
  obtain ⟨ay, by'⟩ := hy
  unfold Chain.cover at ax ay
  simp only [ChainBound, Chain.cover, join]
  constructor
  · omega
  · intro nonzero
    by_cases h : x.s % 3 = 0
    · have hy' : y.s % 3 ≠ 0 := by omega
      have := by' hy'
      omega
    · have := bx h
      omega

/-- Inputs for the mixed markings of the two small atoms. The last
    three clauses use the classification of exceptional markings. -/
structure Small (a : Atom) (k : Kind) : Prop where
  mixed : k ≠ .pure
  positive : 0 < a.s
  colour : a.s ≤ 3*a.m
  matching : a.p ≤ 3
  edges : a.p + a.s ≤ 9
  few : a.s ≤ 3 → a.p = 0
  starOrTriangle : a.s = 3 → a.m = 1 → k = .zero
  six : a.s = 6 → 1 < a.p → k = .zero
  centre : k = .two → a.s ≤ 3

theorem smallStep {a : Atom} {k : Kind} (h : Small a k) : AtomBound a k := by
  obtain ⟨mixed, positive, colour, matching, edges, few, star, six, centre⟩ := h
  refine ⟨?_, fun hk => (mixed hk).elim⟩
  cases k <;> simp [Kind.bonus] at * <;> omega

/-- Suppression of a marked edge. Here p is the number of isolated
    edges in the reduced graph, prior to splitting it into atoms. -/
structure Move (a : Atom) (q : Chain) (t p : Nat) : Prop where
  marks : a.s = q.s + t
  lift : q.m + 1 ≤ a.m
  charges : Accounts q p

/-- Suppressing a marked edge at a vertex of marked degree one,
    when at most two marks disappear. -/
theorem lowStep {a : Atom} {k : Kind} {q : Chain} {t p : Nat}
    (mixed : k ≠ .pure) (move : Move a q t p) (low : t ≤ 2)
    (loss : a.p ≤ p + 2) (endX : k = .two → t = 2 → 1 ≤ q.ends)
    (ih : ChainBound q) : AtomBound a k := by
  obtain ⟨marks, lift, charges⟩ := move
  have covered := coverage charges
  have bound := ih.1
  refine ⟨?_, fun hk => (mixed hk).elim⟩
  cases k <;> simp [Kind.bonus] at * <;> omega

/-- With t = 3 at a vertex of marked degree one, j counts affected
    neighbours of the other endpoint. The end labels specify which
    mixed ends and unused positions the graph proof supplies. -/
structure ThreeEnds (k : Kind) (q : Chain) (j : Nat) : Prop where
  atMostTwo : j ≤ 2
  endX : k ≠ .zero → 1 ≤ q.ends
  endY : 0 < j → 1 ≤ q.ends
  both : k ≠ .zero → 0 < j → 2 ≤ q.ends
  extraY : j ≤ q.extra
  extraX : k = .two → j + 2 ≤ q.extra

theorem threeStep {a : Atom} {k : Kind} {q : Chain} {p j : Nat}
    (mixed : k ≠ .pure) (move : Move a q 3 p) (loss : a.p ≤ p + j)
    (ends : ThreeEnds k q j) (ih : ChainBound q) : AtomBound a k := by
  obtain ⟨marks, lift, charges⟩ := move
  have covered := coverage charges
  obtain ⟨limit, endX, endY, both, extraY, extraX⟩ := ends
  have bound := ih.1
  refine ⟨?_, fun hk => (mixed hk).elim⟩
  cases k <;> simp [Kind.bonus] at * <;> omega

/-- When all non-isolated unmarked edges form stars with z centres,
    s + p + 3*z is the number of edges. Strict positivity of D - p
    can then be rounded up to three. -/
theorem roundThree (s m p n z : Nat) (degree : 2*(s + p + 3*z) = 3*n)
    (positive : 4*s + p < 15*m) : 4*s + p + 3 ≤ 15*m := by omega

/-- Suppression between two vertices of marked degree two. -/
theorem pairStep {a : Atom} {q : Chain} {p n z : Nat}
    (degree : 2*(a.s + a.p + 3*z) = 3*n) (move : Move a q 3 p)
    (loss : a.p ≤ p + 4) (both : 2 ≤ q.ends) (ih : ChainBound q) :
    AtomBound a .zero := by
  obtain ⟨marks, lift, charges⟩ := move
  have covered := coverage charges
  have bound := ih.1
  exact ⟨roundThree _ _ _ _ _ degree (by omega), by simp⟩

/-- Suppression between vertices of marked degrees two and three. -/
theorem fourStep {a : Atom} {q : Chain} {p j n z : Nat}
    (degree : 2*(a.s + a.p + 3*z) = 3*n) (move : Move a q 4 p)
    (limit : j ≤ 2) (loss : a.p ≤ p + j) (both : 2 ≤ q.ends)
    (extra : j ≤ q.extra) (ih : ChainBound q) : AtomBound a .zero := by
  obtain ⟨marks, lift, charges⟩ := move
  have covered := coverage charges
  have bound := ih.1
  exact ⟨roundThree _ _ _ _ _ degree (by omega), by simp⟩

/-- No marks meet either suppressed endpoint. After any empty end
    parts are set aside the two mixed ends may coincide. -/
theorem unmarkedStep {a : Atom} {q : Chain} {p : Nat}
    (marks : a.s = q.s) (lift : q.m ≤ a.m) (charges : Accounts q p)
    (preserved : a.p ≤ p) (both : 2 ≤ q.ends) (ih : ChainBound q) :
    AtomBound a .zero := by
  have covered := coverage charges
  have bound := ih.1
  exact ⟨by simp only [Kind.bonus]; omega, by simp⟩

/-- All edges marked. The two shortcuts are isolated unmarked edges. -/
theorem fullStep {s m n : Nat} {q : Chain}
    (degree : 2*s = 3*n) (move : Move ⟨s,m,0⟩ q 5 2)
    (both : 2 ≤ q.ends) (ih : ChainBound q) : AtomBound ⟨s,m,0⟩ .pure := by
  obtain ⟨marks, lift, charges⟩ := move
  have covered := coverage charges
  have bound := ih.1
  simp only [AtomBound, Kind.bonus] at *
  constructor <;> omega

/-- A single inductive family allows a reduction to use a whole chain,
    and each atom of the chain to have its own reduction. -/
inductive Target where
  | atom (a : Atom) (k : Kind)
  | chain (q : Chain)

def Bound : Target → Prop
  | .atom a k => AtomBound a k
  | .chain q => ChainBound q

inductive Certificate : Target → Prop where
  | empty : Certificate (.atom ⟨0,0,0⟩ .pure)
  | coloured (s m n : Nat) (degree : 2*s = 3*n) (colour : s ≤ 3*m) :
      Certificate (.atom ⟨s,m,0⟩ .pure)
  | small (a : Atom) (k : Kind) (h : Small a k) : Certificate (.atom a k)
  | full (s m n : Nat) (q : Chain) (degree : 2*s = 3*n)
      (move : Move ⟨s,m,0⟩ q 5 2) (both : 2 ≤ q.ends)
      (d : Certificate (.chain q)) : Certificate (.atom ⟨s,m,0⟩ .pure)
  | low (a : Atom) (k : Kind) (q : Chain) (t p : Nat)
      (mixed : k ≠ .pure) (move : Move a q t p) (low : t ≤ 2)
      (loss : a.p ≤ p + 2) (endX : k = .two → t = 2 → 1 ≤ q.ends)
      (d : Certificate (.chain q)) : Certificate (.atom a k)
  | three (a : Atom) (k : Kind) (q : Chain) (p j : Nat)
      (mixed : k ≠ .pure) (move : Move a q 3 p) (loss : a.p ≤ p + j)
      (ends : ThreeEnds k q j) (d : Certificate (.chain q)) : Certificate (.atom a k)
  | unmarked (a : Atom) (q : Chain) (p : Nat)
      (marks : a.s = q.s) (lift : q.m ≤ a.m) (charges : Accounts q p)
      (preserved : a.p ≤ p) (both : 2 ≤ q.ends)
      (d : Certificate (.chain q)) : Certificate (.atom a .zero)
  | pair (a : Atom) (q : Chain) (p n z : Nat)
      (degree : 2*(a.s + a.p + 3*z) = 3*n) (move : Move a q 3 p)
      (loss : a.p ≤ p + 4) (both : 2 ≤ q.ends)
      (d : Certificate (.chain q)) : Certificate (.atom a .zero)
  | four (a : Atom) (q : Chain) (p j n z : Nat)
      (degree : 2*(a.s + a.p + 3*z) = 3*n) (move : Move a q 4 p)
      (limit : j ≤ 2) (loss : a.p ≤ p + j) (both : 2 ≤ q.ends)
      (extra : j ≤ q.extra) (d : Certificate (.chain q)) : Certificate (.atom a .zero)
  | part (a : Atom) (k : Kind) (l r : Cap k) (e i : Nat)
      (ends : Ends l r e i) (d : Certificate (.atom a k)) :
      Certificate (.chain (leaf a l r e i))
  | cut (s m : Nat) (x y : Chain) (split : Split s m x y)
      (dx : Certificate (.chain x)) (dy : Certificate (.chain y)) :
      Certificate (.chain (join s m x y))

theorem sound {g : Target} (d : Certificate g) : Bound g := by
  induction d with
  | empty => simp [Bound, AtomBound, Kind.bonus]
  | coloured s m n degree colour =>
    simp only [Bound, AtomBound, Kind.bonus]
    constructor <;> omega
  | small _ _ h => exact smallStep h
  | full _ _ _ _ degree move both _ ih => exact fullStep degree move both ih
  | low _ _ _ _ _ mixed move low loss endX _ ih =>
    exact lowStep mixed move low loss endX ih
  | three _ _ _ _ _ mixed move loss ends _ ih =>
    exact threeStep mixed move loss ends ih
  | unmarked _ _ _ marks lift charges preserved both _ ih =>
    exact unmarkedStep marks lift charges preserved both ih
  | pair _ _ _ _ _ degree move loss both _ ih =>
    exact pairStep degree move loss both ih
  | four _ _ _ _ _ _ degree move limit loss both extra _ ih =>
    exact fourStep degree move limit loss both extra ih
  | part _ _ _ _ _ _ ends _ ih => exact leafStep ih ends
  | cut _ _ _ _ split _ _ hx hy => exact splitStep split hx hy

/-- On mixed atoms, k.bonus is respectively 3, 5 and 6. -/
theorem atom {a : Atom} {k : Kind} (d : Certificate (.atom a k)) :
    4*a.s + a.p + k.bonus ≤ 15*a.m := (sound d).1

/-- Chain inequality in half units, including any local improvements. -/
theorem chain {q : Chain} {p : Nat} (d : Certificate (.chain q))
    (charges : Accounts q p) :
    8*q.s + 2*p + 3*q.ends + q.extra ≤ 30*q.m := by
  have bound := (sound d).1
  have covered := coverage charges
  omega

/-- At the root, we only need the mark count and the optimum. -/
def Derivation (s m : Nat) : Prop :=
  ∃ q : Chain, q.s = s ∧ q.m = m ∧ Certificate (.chain q)

theorem marked {s m : Nat} (d : Derivation s m) : 4*s ≤ 15*m := by
  obtain ⟨q, rfl, rfl, h⟩ := d
  have := (sound h).1
  omega

/-- If the mark count is not divisible by three, the decomposition
    must use a mixed atom. This is the second invariant in ChainBound. -/
theorem mixedSurplus {s m : Nat} (d : Derivation s m) (residue : s % 3 ≠ 0) :
    4*s + 3 ≤ 15*m := by
  obtain ⟨q, rfl, rfl, h⟩ := d
  exact (sound h).2 residue

theorem problem52 (n m edges : Nat) (degree : 2*edges = 3*n)
    (d : Derivation edges m) : 2*n ≤ 5*m ∧ 10*(edges - m) ≤ 11*n := by
  have := marked d
  omega

/-- For s = |E| - 1, D is congruent to one modulo three.
    Thus the mixed surplus of three rounds up to four. -/
theorem avoidOne (n m edges : Nat) (degree : 2*edges = 3*n)
    (d : Derivation (edges - 1) m) : 2*n ≤ 5*m ∧ 10*(edges - m) ≤ 11*n := by
  by_cases h : edges = 0
  · omega
  have nonzero : (edges - 1) % 3 ≠ 0 := by omega
  have := mixedSurplus d nonzero
  have four : 4*(edges-1) + 4 ≤ 15*m := by omega
  omega

/-- Four nonempty corners of crossing three-edge cuts, with the six
    counts of edges between pairs of corners. The cut inequalities
    alone exclude this configuration. -/
theorem noCrossing (ab ac ad bc bd cd : Nat)
    (a : 3 ≤ ab + ac + ad) (b : 3 ≤ ab + bc + bd)
    (c : 3 ≤ ac + bc + cd) (d : 3 ≤ ad + bd + cd)
    (first : ac + ad + bc + bd = 3) (second : ab + ad + bc + cd = 3) :
    False := by omega

namespace Examples

private def vacant (k : Kind) : Cap k := ⟨0, 0, by decide, by simp, by simp, by simp⟩

/-- A small mixed atom with one prescribed edge left unmarked. -/
theorem k4Restricted : Derivation 5 2 := by
  let a : Atom := ⟨5,2,1⟩
  let c := vacant .zero
  have h : Small a .zero := by constructor <;> decide
  exact ⟨leaf a c c 0 0, rfl, rfl, .part a .zero c c 0 0 .none (.small _ _ h)⟩

/- Numerical data for the Petersen labelling in the paper. Suppress 05
   and then 12. The two triangles 469 and 378 have boundary edges
   34, 68, 79 in this order. The first cap receives only 79. Both
   capped atoms have three marks (a star and a triangle respectively).
   The edge 46 loses two incident marks, paid by two half charges.
   This example checks the data, without reconstructing the graph. -/
private def xTable : Cut.Table :=
  ⟨1, fun i => if i = 2 then 0 else 1, by decide⟩

private def yTable : Cut.Table :=
  ⟨1, fun i => if i = 2 then 1 else 0, by decide⟩

private def halfPair : Cap .zero :=
  ⟨0, 2, by decide, by simp, by simp, by simp⟩

private def triangle : Atom := ⟨3,1,0⟩

private theorem capped : Certificate (.atom triangle .zero) := by
  apply Certificate.small
  constructor <;> decide

private def xPart := leaf triangle (vacant .zero) halfPair 1 0
private def yPart := leaf triangle (vacant .zero) (vacant .zero) 1 1

private def prismCut : Split 6 2 xPart yPart where
  l := xTable
  r := yTable
  w := fun _ => true
  u := 2
  v := 1
  parent := by decide
  first := by decide
  second := by decide
  optimumX := ⟨by decide, by decide, .inl rfl⟩
  optimumY := ⟨by decide, by decide, .inl rfl⟩
  gluing := ⟨by decide, by decide⟩

private theorem prism : Certificate (.chain (join 6 2 xPart yPart)) := by
  apply Certificate.cut _ _ _ _ prismCut
  · exact .part _ _ _ _ _ _ (.single 0 (by decide) rfl (by decide) (by decide)) capped
  · exact .part _ _ _ _ _ _ (.single 1 (by decide) rfl (by decide) (by decide)) capped

private theorem eight : Certificate (.atom ⟨10,3,2⟩ .zero) := by
  refine .four _ _ 1 1 8 0 (by decide) ?_ (by decide) (by decide)
    (by decide) (by decide) prism
  exact ⟨rfl, by decide, ⟨0,0,1,0,0, by decide⟩⟩

theorem petersenData : Derivation 15 4 := by
  let c := vacant .zero
  let q := leaf ⟨10,3,2⟩ c c 2 0
  have hq : Certificate (.chain q) :=
    .part _ _ _ _ _ _ (.both 0 (by decide) rfl rfl (by decide) (by decide)) eight
  have hp : Certificate (.atom ⟨15,4,0⟩ .pure) := by
    refine .full _ _ 10 q (by decide) ?_ (Nat.le_refl 2) hq
    exact ⟨rfl, Nat.le_refl 4, ⟨2,0,0,0,0, by simp [q, leaf]⟩⟩
  let v := vacant .pure
  exact ⟨leaf ⟨15,4,0⟩ v v 0 0, rfl, rfl, .part _ _ _ _ _ _ .none hp⟩

end Examples

end Sharp

#check Sharp.sound
#check Sharp.atom
#check Sharp.chain
#check Sharp.marked
#check Sharp.mixedSurplus
#check Sharp.problem52
#check Sharp.avoidOne
#check Sharp.Examples.k4Restricted
#check Sharp.Examples.petersenData

#print axioms Sharp.noCrossing
#print axioms Sharp.capBound
#print axioms Sharp.capSurplus
#print axioms Sharp.coverage
#print axioms Sharp.leafStep
#print axioms Sharp.splitStep
#print axioms Sharp.smallStep
#print axioms Sharp.lowStep
#print axioms Sharp.threeStep
#print axioms Sharp.roundThree
#print axioms Sharp.pairStep
#print axioms Sharp.fourStep
#print axioms Sharp.unmarkedStep
#print axioms Sharp.fullStep
#print axioms Sharp.sound
#print axioms Sharp.atom
#print axioms Sharp.chain
#print axioms Sharp.marked
#print axioms Sharp.mixedSurplus
#print axioms Sharp.problem52
#print axioms Sharp.avoidOne
#print axioms Sharp.Examples.k4Restricted
#print axioms Sharp.Examples.petersenData
