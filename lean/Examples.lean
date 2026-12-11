import Kernel

/-! Closed examples of the numeric induction. These instantiate the
    parameters of the small graphs, not their adjacency lists. -/
namespace Examples
open Kernel

theorem k4 : Derivation ⟨4,6,2,.none⟩ :=
  .base _ (by decide) (by intro h; exact (False.elim ((by decide : ¬ 6 ≤ 4) h.1)))
    (by intro _ h; contradiction)

theorem k33covered : Derivation ⟨6,7,3,.one⟩ :=
  .base _ (by decide) (by intro _; decide) (by intro _ h; contradiction)

/-- Suppressing a rung of the eight-vertex Möbius ladder gives K3,3 with two independent
    shortcuts. The four marked edges next to the chosen edge disappear. -/
theorem wagner : Derivation ⟨8,12,4,.none⟩ := by
  refine .erase _ ⟨6,7,3,.one⟩ ?_ k33covered
  exact { l := 2, r := 2, order := by decide, smaller := by decide,
          left := by decide, right := by decide, loss := by decide, lift := by decide,
          boundary := by simp, double := by simp, disjoint := by intros; decide,
          preserve := by simp, coverage := by intros; decide }

example : 3*8+2 ≤ 8*4 ∧ 8*(12-4)+2 ≤ 9*8 :=
  problem52 8 4 12 (by decide) (by decide) wagner

#print axioms wagner
end Examples
