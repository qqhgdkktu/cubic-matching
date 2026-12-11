import Std

/-! Four possible states at a capped three-edge cut. State 0 is always
available. An entry at i is the maximum number of *internal* deletions
possible when cap edge i is forced, before deciding whether i is marked.
The feasibility of gluing equal states is a graph input. -/
namespace Cut

structure Table where
  free : Nat
  forced : Fin 3 → Nat
  restore : ∀ i, forced i ≤ free

abbrev Marks := Fin 3 → Bool

def bit (b : Bool) : Nat := if b then 1 else 0
def count (w : Marks) : Nat := bit (w 0) + bit (w 1) + bit (w 2)

def left (l : Table) (w : Marks) : Marks :=
  fun i => w i && decide (l.forced i < l.free)
def right (l : Table) (w : Marks) : Marks :=
  fun i => w i && decide (l.forced i = l.free)

/-- A finite maximum via its upper bounds and a witness. -/
structure Opt (t : Table) (v : Marks) (m : Nat) : Prop where
  empty : t.free ≤ m
  cap : ∀ i, v i = true → t.forced i + 1 ≤ m
  witness : m = t.free ∨ ∃ i, v i = true ∧ m = t.forced i + 1

structure Glue (l r : Table) (w : Marks) (m : Nat) : Prop where
  empty : l.free + r.free ≤ m
  cap : ∀ i, w i = true → l.forced i + r.forced i + 1 ≤ m

theorem partition (l : Table) (w : Marks) :
    count (left l w) + count (right l w) = count w := by
  have slot (i : Fin 3) : bit (left l w i) + bit (right l w i) = bit (w i) := by
    have := l.restore i
    by_cases h : l.forced i = l.free
    · simp [bit, left, right, h]
    · have hlt : l.forced i < l.free := by omega
      simp [bit, left, right, h, hlt]
  have := slot 0
  have := slot 1
  have := slot 2
  unfold count
  omega

theorem transfer {l r : Table} {w : Marks} {a b m : Nat}
    (x : Opt l (left l w) a) (y : Opt r (right l w) b)
    (join : Glue l r w m) : a + b ≤ m := by
  have leftBound : a ≤ l.free := by
    rcases x.witness with e | ⟨i, hi, e⟩
    · exact Nat.le_of_eq e
    · simp [left] at hi
      omega
  rcases y.witness with e | ⟨i, hi, e⟩
  · have := join.empty
    omega
  · simp [right] at hi
    have := join.cap i hi.1
    omega

/-- Each matching internal to an odd shore covers at most floor(r/2)
    edges. The degree equation then forces a marked internal edge. -/
theorem shore (r inside marked red blue : Nat)
    (size : 3 ≤ r) (odd : r % 2 = 1) (degree : 3*r = 2*inside + 3)
    (cover : inside ≤ marked + red + blue)
    (redMatching : 2*red ≤ r) (blueMatching : 2*blue ≤ r) : 0 < marked := by
  omega

/-- If a cut splits both pieces of a join, the corresponding two
    cuts in a capped piece count its t surviving cap edges once and
    its internal crossing edges twice. -/
theorem bothPieces (t a b : Nat) (ports : t ≤ 3)
    (one : 4 ≤ 2*a + t) (two : 4 ≤ 2*b + t) : 2 ≤ a + b := by
  omega

/-- Splitting both pieces in the cubic three-edge-connected join. -/
theorem cubicJoin (a b : Nat) (one : 6 ≤ 2*a + 3)
    (two : 6 ≤ 2*b + 3) : 3 ≤ a + b := by
  omega

#print axioms partition
#print axioms transfer
#print axioms shore
#print axioms bothPieces
#print axioms cubicJoin
end Cut
