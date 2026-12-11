# Formal scope of the marked-edge proof

From the repository root run `lean/check.sh` with Lean 4.36.0. The script compiles the modules into a fresh temporary directory with warnings treated as errors. No mathlib checkout or network access is required once the compiler is installed. See the [actual output](../verification/lean.txt).

## Meaning of the final type

A state records order `n`, number `s` of marked edges, optimal marked cardinality `m` and the class of the unmarked edges. The four classes distinguish no unmarked edge, a nonempty matching, a union of two matchings that is not itself a matching, and the remaining cases.

[Kernel.marked](Kernel.lean) has type `Derivation p → Bound p` for each state. It proves both inequalities by structural induction. [Kernel.problem52](Kernel.lean) specialises to all edges marked. Its input includes the degree sum and a derivation. Its conclusion is

```lean
3 * n + 2 ≤ 8 * m ∧ 8 * (edges - m) + 2 ≤ 9 * n
```

`Kernel.avoidOne` treats one unmarked edge when the order is at least six. A derivation is inductive data, with constructors for an empty marking, the small graph case, a split and an edge deletion. The short closed examples in [Examples.lean](Examples.lean) instantiate numerical data for the complete graph on four vertices and one reduction of the Wagner graph. They do not reconstruct those graphs.

## Correspondence with the paper

| Manuscript | Lean result | Graph input supplied in the paper |
|---|---|---|
| Lemma 3 | [Cut.partition, Cut.transfer, Cut.shore](Cut.lean) | The four feasible states, internal optima, the gluing property, degree sum and matching capacities on odd shores |
| Lemma 4 | [Reduction.reduced, expand, internal](Reduction.lean) | Identification of the paths and cut sides, distinct neighbours, existence of the reduced graph, lifting of actual matchings |
| Theorem 2 | [Kernel.splitStep, moveStep, marked](Kernel.lean) | Choice of the central edge, small graph decompositions, feasibility of an opposite pair, classification of the two new edges |
| Theorem 1 | [Kernel.problem52](Kernel.lean) | The fact that every graph in the class supplies a derivation, with the recorded maximum cardinality |

The local cut identities in Reduction are checked separately. They do not construct the graph instances of `Kernel.Move`. There is no Lean theorem here taking a graph and proving existence of its derivation. In particular, printing the axiom list does not remove explicit hypotheses from a theorem type. Proposition 5 is a paper argument.

The main theorem depends only on the Lean foundations `propext`, `Classical.choice` and `Quot.sound`. The sources use no proof placeholders or additional axioms.
