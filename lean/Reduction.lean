import Std

/-! Elementary cut checks for deletion of uv and suppression of u and v.
The endpoints of a shortcut and the suppressed vertex are represented
by their sides of a cut. -/
namespace Reduction

def crosses (x y : Bool) : Nat := if x = y then 0 else 1

theorem place (a b c d : Bool) :
    crosses a a + crosses a b + crosses c c + crosses c d + crosses a c ≤
      crosses a b + crosses c d + 1 := by
  cases a <;> cases b <;> cases c <;> cases d <;> decide

/-- The extra contribution from restoring uv is at most one. -/
theorem reduced (other : Nat) (a b c d : Bool)
    (original : 4 ≤ other + crosses a a + crosses a b +
      crosses c c + crosses c d + crosses a c) :
    3 ≤ other + crosses a b + crosses c d := by
  have := place a b c d
  omega

theorem path (a u b : Bool) :
    crosses a b ≤ crosses a u + crosses u b := by
  cases a <;> cases u <;> cases b <;> decide

/-- A nontrivial cut on surviving vertices cannot get smaller after
    expansion of the two shortcuts. -/
theorem expand (other : Nat) (a u b c v d : Bool)
    (lower : 2 ≤ other + crosses a b + crosses c d) :
    2 ≤ other + crosses a u + crosses u b + crosses c v + crosses v d := by
  have := path a u b
  have := path c v d
  omega

/-- The only remaining cuts are supported on the two inserted vertices. -/
theorem internal (s u v : Bool) (different : s ≠ u ∨ s ≠ v) :
    2 ≤ crosses s u + crosses u s + crosses s v + crosses v s := by
  cases s <;> cases u <;> cases v <;> simp [crosses] at *

/-- At four marked edges, take a marked centre adjacent to an unmarked
    edge. If no mark survives, the other three marks are split 2+1
    between its endpoints. -/
theorem four (l r : Nat) (hl : l ≤ 2) (hr : r ≤ 2)
    (lost : 1 + l + r = 4) : 0 < l ∧ 0 < r := by omega

#print axioms reduced
#print axioms expand
#print axioms internal
#print axioms four
end Reduction
