# Formal scope of the marked-edge proof

Run `lean/check.sh` from the repository root with [Lean 4.36.0](../lean-toolchain). It compiles all five modules in a fresh temporary directory with warnings treated as errors. No mathlib checkout or network access is required once the compiler is installed. See the [types and axiom audit](../verification/lean.txt).

## The sharp result

[Sharp.lean](Sharp.lean) checks induction on **numerical reduction certificates** for Theorem 5. The two main consequences have the following types, with `m` the optimum parameter.

```lean
Sharp.problem52 (n m edges : Nat) (degree : 2 * edges = 3 * n)
    (d : Sharp.Derivation edges m) :
    2 * n ≤ 5 * m ∧ 10 * (edges - m) ≤ 11 * n

Sharp.avoidOne (n m edges : Nat) (degree : 2 * edges = 3 * n)
    (d : Sharp.Derivation (edges - 1) m) :
    2 * n ≤ 5 * m ∧ 10 * (edges - m) ≤ 11 * n
```

`Sharp.Derivation s m` asserts the existence of a numerical decomposition with mark count `s` and optimum parameter `m`. Lean does not construct this decomposition from an arbitrary graph. The hypotheses of the formal theorems are essential.

| Result | Content |
|---|---|
| `Sharp.sound` | Induction over the atom and chain constructors of `Sharp.Certificate` |
| `Sharp.atom` | $4s+p+q_i\le15m$ with bonuses $3,5,6$ on mixed atom types $0,1,2$ |
| `Sharp.noCrossing` | Incompatibility of the six edge counts for four nonempty corners of crossing three-edge cuts |
| `Sharp.capBound`, `capSurplus`, `coverage` | Capacity and cost of supplied cap positions, with charges in half units and five classes of isolated edges |
| `Sharp.chain` | $8s+2p+3e+i\le30m$ with $e$ mixed ends counted and $i$ additional half units |
| `Sharp.splitStep` | Uses `Cut.partition` and `Cut.transfer`. The lower bound needs only the forward inequality of Lemma 3 |
| `Sharp.smallStep`, `lowStep`, `threeStep`, `unmarkedStep`, `pairStep`, `fourStep`, `fullStep` | Numerical base cases and reductions in Section 6, including `roundThree` for equation (9) |
| `Sharp.marked`, `mixedSurplus` | $4s\le15m$, with a surplus of at least three if $s$ is nonzero modulo three |

The graph proof supplies the small-order classification, the choice and lifting of suppressions, the cut tables and gluing, the chain decomposition, bounds on individual losses, disjoint charged positions and eligibility of the mixed end labels and the unused positions. If there is a single mixed atom, both end labels can refer to it. One unused cap can represent a mixed atom after discarding empty end parts. The existence of these data, graph-level optimality, and the constructions of Propositions 6 and 7 remain paper arguments.

## A worked numerical certificate

`Sharp.Examples.k4Restricted` supplies `Sharp.Derivation 5 2`. For `Sharp.Examples.petersenData` the labelling is that of Proposition 6. Suppress 05 and then 12. The data are

| Graph | Marks | Maximum | Isolated unmarked edges |
|---|---:|---:|---|
| Petersen graph | 15 | 4 | none |
| After the first suppression | 10 | 3 | 14, 78 |
| After the second suppression | 6 | 2 | 46 |

The final graph splits into 469 and 378. Order the cut edges as 34, 68, 79. The tables, including the free state, are $(1,1,1,0)$ and $(1,0,0,1)$. The first cap receives only 79. The isolated edge 46 loses its marks at 34 and 68, accounted for by two half charges in the first part. Lean checks the supplied certificate. [The Python test](../tests/sharp_example.py) separately reconstructs the graphs and recomputes the numbers. See its [output](../verification/sharp-example.txt).

## The cut identity and the short proof

[Cut.lean](Cut.lean) proves `exactTransfer` for binary markings under the numerical gluing and projection hypotheses. `oneComponent` is the count behind connectivity of the shores. `weightPartition` and `weightedTransfer` use nonnegative **integer** weights. The paper's argument also permits nonnegative real weights.

[Reduction.lean](Reduction.lean) proves the local cut inequalities used after deleting one edge. [Kernel.lean](Kernel.lean) proves Theorem 2 by induction on its own reduction data. `Kernel.problem52` yields the preliminary $8m\ge3n+2$ bound. `Kernel.avoidOne` handles one excluded edge for $n\ge6$. [Examples.lean](Examples.lean) instantiates the short proof with numerical data for the complete graph of order four and a reduction of the Wagner graph.

The audit for `Sharp.sound`, `Sharp.problem52` and `Sharp.avoidOne` reports only `propext`, `Classical.choice` and `Quot.sound`. The sources contain no proof placeholders or additional axioms. The audit reports logical dependencies. It does not discharge the explicit hypotheses shown above.
