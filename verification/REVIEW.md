# Verification record, revision of 15 December 2026

The [question on page 13 of Chu and Fujita](https://arxiv.org/pdf/2612.16664v1#page=13) concerns simultaneous edge deletion and 2-vertex-connectivity of the complement. It does not require the matching to avoid an edge. The revision proves the stronger version in Theorem 1.

## Mathematical checks

The proof underwent separate AI-assisted reviews starting from the problem and the written argument. These checks are internal. No journal referee report or claim of priority is implied.

* **Lemma 3.** A disconnected retained shore would need at least four surviving cut edges. With at most three available, both shores are connected. Contracting either and restoring an unmarked copy gives the reverse inequality. The nonnegative weight split was checked independently by comparing the four feasible states.
* **Sections 5 and 6.** The review examined the order of the cuts, original vertices and cap-to-cap edges, the exceptional empty complete graph on four vertices, disjointness of positions, and the additional two unused positions for type 2. A small-order estimate in a preliminary draft needed the observation that an isolated unmarked edge has four distinct adjacent marks. The revised proof includes it. The two-end estimates explicitly distinguish the case of an empty end. The final congruence uses independence of the vertices of marked degree zero and absence of vertices of marked degree one.
* **Protected edge.** If the mark count is not divisible by three, decomposition must produce a mixed atom. For one unmarked edge the resulting surplus rounds from three to four. This step uses the full atom statement.
* **Sharpness.** A fragment together with its boundary projects to a copy of the Petersen graph, where a removable perfect matching is impossible. The matching in Proposition 6 leaves the paths 0–4–3, 0–5–8–3 and 0–1–6–9–7–2–3. The bipartite prism ensures each original prism edge is counted exactly once. Proposition 7 also treats the case of a perfect optimum.

In the earlier verification of the short proof, a numerical example was corrected. Suppression at a cube edge gives a triangular prism. The example in `Examples.lean` uses the Wagner graph, whose reduction at 04 instead gives the complete bipartite graph with parts {1,3,6} and {2,5,7}.

The unit-cost cut relaxation in Section 7 was checked separately. Summing singleton constraints counts each edge twice. The assignment of two thirds on every edge uses only 3-edge-connectivity. The extremal family has integral optimum $11t$ and fractional optimum $10t$. This statement uses neither arbitrary costs nor a prescribed-edge constraint.

## Exact values and classification

Separate internal reviews reconstructed the construction in Section 8, the argument for the exceptional order and the necessity and sufficiency proof of Theorem 11. The following points were checked in particular.

* The two outer shifts of the bipartite base form two cycles when the class size is even. All edges of the middle shift then cross between these cycles. The orders requiring separate treatment are 4, 10, 12 and 20.
* For the graph obtained from $K_4$ by replacing two vertices, deleting the edge between the fragments would count it in both projections. Nine deletions therefore force the edge between the two unchanged vertices and four internal deletions in each fragment. There are twelve choices per fragment.
* In Lemma 10, equality in (12) leaves no extra locally isolated edge. A loss at both ends of an internal isolated edge would give a four-cycle in the original graph. The exceptional empty $K_4$ of Figure 2 would instead create an extra locally isolated edge at the cap. This leaves three crossing isolated edges, so at least three degree-two vertices are discarded at every split.
* The shortest-cycle argument treats girth five separately. Along the chosen path a retained end keeps the rest of the marked path. The eventual marked cycle forces zero splits. The count of the remaining vertices then gives a cut of size at most one unless the original atom is the Petersen graph.
* Every original edge has exactly one marked copy along a path in the tree of pieces. Merging adjacent empty pieces leaves bipartite pieces, each with a whole colour class assigned to joins. Conversely every final edge projects to exactly one Petersen piece. The order is ten times the number of these pieces. Two such pieces are impossible, proving the order-20 lower bound without a census.

The argument concerns literal equality $5\mu(G)=2n$. A graph attaining the rounded estimate may fail the residue test in Proposition 9. The order-22 control below illustrates this distinction.

## Formal verification

[Lean 4.36.0](../lean-toolchain) compiled the six modules with warnings treated as errors. A separate clean build reproduced the [type and axiom output](lean.txt). The principal sharp results depend only on `propext`, `Classical.choice` and `Quot.sound`. See the [formal scope](../lean/README.md) for all graph inputs that the numerical induction assumes. The [worked example](sharp-example.txt) checks the two suppressions and both tables used by `Sharp.Examples.petersenData`.

[Equality.lean](../lean/Equality.lean) checks ten implications under explicit hypotheses in Sections 8 and 9. In particular, `pathStep` assumes the step inequality, `noSplits` assumes the marked cycle count, and `excludeTwenty` assumes the restriction on the number of Petersen pieces. The classification is a paper proof.

## Finite checks

The Python and C++ programs share the [graph6 census](../tests/fixtures/README.md). Python enumerates matchings by free vertices and checks for articulation points. The C++ implementation enumerates by edge index and tests connectivity after deleting each vertex. Both produced the same totals and distributions of optima.

| Quantity | Count |
|---|---:|
| Connected cubic graphs, orders 4 to 14 | 621 |
| 3-connected graphs | 419 |
| Atoms | 111 |
| Matchings including the empty matching | 1,223,798 |
| 2-removable matchings | 913,087 |
| All nonempty markings | 730,546,845 |
| Markings meeting the second hypothesis of Theorem 2 | 149,087,816 |
| Nonempty markings with equality in (5) | 6 |
| Mixed markings on atoms | 181,051,746 |
| Type 0 | 12,658,138 |
| Type 1 | 167,399,306 |
| Type 2 | 994,302 |

For each representative of order $n$ the program tests $2^{3n/2}-1$ nonempty markings. Automorphism-equivalent subsets on the same representative are counted separately. The [C++ output](independent.txt) was reproduced byte for byte. A separate implementation for review used deletion of each retained edge to test bridgelessness and a subset maximum transform. It independently reproduced the counts above on the same input lists. The standalone review code is not required for the supplied reproduction commands.

The [Python census](census.txt) and [transition tests](binary.txt) also cover 2,187 single-edge reductions and 1,648,853 individual lifts. The support tests use all 476,203 nonempty markings through order 10 and eight fixed markings per graph at orders 12 and 14. The [weight test](weighted.txt) compares direct optimization with both orientations of each of 738 essential cuts using four weight vectors. Of these 5,904 tests, the total number of cut-edge occurrences given strictly positive weight on both copies is 4,256.

The [extended census](two-fifths.txt) takes all edges as eligible in each ordinary input graph. There are 6,339,157 eligible inputs out of 7,875,918 through order 22. Order 22 relies on the House of Graphs list. Tests at larger orders cover selected snarks and substitutions only. A second run of the extended test with checksum-verified inputs reproduced the entire log byte for byte. The histogram totals, four expanded examples and all 231 pairs for the order-22 minimizer were checked separately. See [the methods and data sources](../tests/two_fifths/README.md). No finite check is used as a premise of the general proof.

## Order-20 census and examples

The canonical lists from nauty 2.8.9 and House of Graphs agreed on 510,489 distinct connected cubic graphs. Of these, 396,150 were 3-connected. A direct search for size-nine matchings, a search by protected edge and a cycle-space computation found the same exceptional graph and edge. On the 848 non-Hamiltonian eligible graphs, the cycle-space program counted 252,352 distinct size-nine edge sets. The other 395,302 eligible graphs are Hamiltonian. For just one isomorphism class the intersection of all size-nine solutions is nonempty. The claim of uniqueness is computational.

The three labellings of the exceptional graph have the same canonical form. In each, a direct list of 144 solutions agrees in count and intersection with the product of the twelve choices in each Petersen fragment. The stored order-20 witness is checked against the first of those labellings, including the edge to retain and the eight-edge solution. A second check of all 49 examples uses cycle signatures and cut bounds. The tree examples include adjacent assignments and the case where every vertex of a central Petersen piece is assigned. A repeat run with the two verified input files reproduced the [log](pointwise.txt) byte for byte. See the [algorithms and commands](../tests/pointwise/README.md).

## Manuscripts

Both A4 PDFs were typeset from LaTeX with Tectonic, independently of the Word editions. The PDFs and the LibreOffice previews have 15 pages in English and 16 in Russian. Their pagination can vary with the installed fonts. The Russian preview used Liberation Serif for Times New Roman. Both Word documents include the twelve numbered displays as editable Office Math, two diagrams and seven references. The title, headers, equation numbers, author metadata, principal counts and eight external link targets were compared. See [build instructions](../manuscript/README.md) and [SHA-256 hashes](SHA256SUMS).
