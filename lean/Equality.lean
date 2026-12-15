import Sharp

/-!
Numerical consequences of equality. The inputs explicitly include the
marking certificates and the identities supplied by the graph operations.
No graph construction or classification is encoded by these statements.
-/
namespace EqualityAudit

theorem order (n m : Nat) (even : n % 2 = 0) (tight : 5*m = 2*n) :
    n % 10 = 0 := by omega

/-- Target specified without reference to the implementation. -/
def CutTarget : Prop :=
  ∀ a b k s₁ s₂ m₁ m₂ : Nat,
    k ≤ 3 →
    2*s₁ + 3 = 3*a + 2*k →
    2*s₂ + 2*k = 3*b + 3 →
    Sharp.Derivation s₁ m₁ → Sharp.Derivation s₂ m₂ →
    15*(m₁+m₂) = 4*(s₁+s₂) →
    (k = 0 ∧ a%10 = 1 ∧ b%10 = 9) ∨ (k = 3 ∧ a%10 = 9 ∧ b%10 = 1)

theorem splitResidues : CutTarget := by
  intro a b k s₁ s₂ m₁ m₂ hk ha hb d₁ d₂ tight
  have x := Sharp.marked d₁
  have y := Sharp.marked d₂
  have l : 15*m₁ = 4*s₁ := by omega
  have r : 15*m₂ = 4*s₂ := by omega
  have u : s₁ % 15 = 0 := by omega
  have v : s₂ % 15 = 0 := by omega
  omega

/-- Two distinct mixed end pieces force a surplus of at least six. -/
theorem incompatibleEnds (s m s₁ m₁ s₂ m₂ s₀ m₀ : Nat)
    (marks : s = s₁+s₂+s₀+5)
    (lift : m₁+m₂+m₀+1 ≤ m)
    (left : 4*s₁+3 ≤ 15*m₁)
    (right : 4*s₂+3 ≤ 15*m₂)
    (middle : 4*s₀ ≤ 15*m₀) :
    4*s < 15*m := by omega

/-- The order left by k unsubstituted vertices of the chosen class.
    The preceding application to graphs is an external argument. -/
theorem roundExact (q k : Nat) (hk : k < 5) :
    (2*(10*q+2*k)+4)/5 = 4*q+k := by omega

theorem cover (n : Nat) (hn : 4 ≤ n) (he : n % 2 = 0) :
    n = 4 ∨ n = 10 ∨ n = 12 ∨ n = 20 ∨
    ∃ q k : Nat, n = 10*q+2*k ∧ k < 5 ∧ 3 ≤ q+k ∧ (2*n+4)/5 = 4*q+k := by
  by_cases h : n = 4 ∨ n = 10 ∨ n = 12 ∨ n = 20
  · omega
  · right; right; right; right
    let q := n / 10
    let k := n / 2 - 5*q
    have eq : n = 10*q+2*k := by unfold k q; omega
    have hk : k < 5 := by unfold k q; omega
    have ht : 3 ≤ q+k := by omega
    refine ⟨q,k,eq,hk,ht,?_⟩
    exact (congrArg (fun x : Nat => (2*x+4)/5) eq).trans (roundExact q k hk)

/-- Arithmetic conclusion using explicit lower and upper inputs.
    The order-20 lower bound follows on paper from the equality classification.
    The census provides a separate check. -/
theorem pointwise (n m q k : Nat) (order_eq : n = 10*q+2*k) (hk : k < 5)
    (lower : 2*n ≤ 5*m) (projection : m ≤ 4*q+k) :
    m = (2*n+4)/5 := by omega

/-- The nonnegative terms in (12) are measured in half units.
    The inequality for the two end terms is supplied by Section 5. -/
theorem tightBudget (left right middle extra : Nat)
    (l : 3 ≤ left) (r : 3 ≤ right)
    (total : left+right+middle+extra = 6) :
    left = 3 ∧ right = 3 ∧ middle = 0 ∧ extra = 0 := by omega

/-- At each step b increases by two before taking a possible end atom. -/
theorem pathStep (b b' j k lost : Nat) (bound : b + 3*k ≤ 2*j+2)
    (step : b' + 3*lost ≤ b + 2) :
    b' + 3*(k+lost) ≤ 2*(j+1)+2 := by omega

/-- The marked cycle in Lemma 10 rules out any step with a split. -/
theorem noSplits (g m k b : Nat) (length : 2*m ≤ g-1)
    (girth : 5 ≤ g) (cycle : g ≤ b) (path : b+3*k ≤ 2*m+2) :
    k = 0 ∧ b ≤ g+1 := by omega

/-- Given the structural conclusions of Theorem 11, two Petersen
    pieces are impossible in a connected tree of the stated form. -/
theorem excludeTwenty (n t : Nat) (order_eq : n = 10*t)
    (tree : t = 1 ∨ 3 ≤ t) : n ≠ 20 := by omega

#print EqualityAudit.CutTarget
#check order
#check splitResidues
#check incompatibleEnds
#check roundExact
#check cover
#check pointwise
#check tightBudget
#check pathStep
#check noSplits
#check excludeTwenty
#print axioms order
#print axioms splitResidues
#print axioms incompatibleEnds
#print axioms roundExact
#print axioms cover
#print axioms pointwise
#print axioms tightBudget
#print axioms pathStep
#print axioms noSplits
#print axioms excludeTwenty
end EqualityAudit
