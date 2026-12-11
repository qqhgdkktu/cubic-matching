# Verification record, 12 December 2026

The question was checked against [Chu and Fujita, v1, p. 13](https://arxiv.org/pdf/2612.16664v1#page=13). The target is simultaneous deletion, with vertex connectivity two in the complement. The original problem imposes no forbidden edge.

## Mathematical review

A separate AI-assisted review started with the source problem and the manuscript, without the development conversation. It rederived the assignment of the three cut edges, the induction with two simultaneous bounds, and the Petersen substitution calculation. The review found no outstanding mathematical objection to the proof. This is not a journal referee report or a claim of priority.

One error in the interpretation of a numerical Lean example was found and corrected. Suppressing the endpoints of a deleted cube edge gives a triangular prism. The example now uses the eight-vertex Wagner graph, the cycle on 0 through 7 with opposite vertices joined. Deleting edge 04 and suppressing its endpoints adds 17 and 35. The reduced graph is the complete bipartite graph with parts {1,3,6} and {2,5,7}. The example does not enter the proof of the bound.

The manuscript also makes explicit why, in Proposition 5, at most one edge of the fragment boundary is deleted. This ensures that capping preserves the matching constraint. The marked-edge statement yields the prescribed-edge corollary by leaving one edge unmarked.

## Formal verification

[Lean 4.36.0](../lean-toolchain) compiled the four source modules with warnings treated as errors. The [audit](lean.txt) includes the types of the main results. The only dependencies reported for the main theorem are propext, Classical.choice and Quot.sound. The [scope note](../lean/README.md) lists the graph inputs that remain mathematical arguments in the paper. In particular, Lean checks the conclusion given a derivation.

## Independent finite enumeration

The Python and C++ programs take the same [graph6 census](../tests/fixtures/README.md) as input. For each of its 419 qualifying graphs the Python program enumerates matchings by free vertices and checks for articulation points. The separate C++ implementation enumerates by edge index and tests connectivity after deleting each vertex. Both produced the same totals and the same distribution of optima at every order.

| Quantity | Count |
|---|---:|
| Connected cubic graphs, orders 4 to 14 | 621 |
| 3-connected graphs | 419 |
| Matchings including the empty matching | 1,223,798 |
| 2-removable matchings | 913,087 |
| All nonempty edge subsets in the C++ test | 730,546,845 |
| Subsets satisfying the additional hypotheses of Theorem 2 | 149,087,816 |

For each representative of order n there are exactly 2^(3n/2) − 1 nonempty markings. The C++ program tested both bounds on the full relevant domains. It also checked the four internal maxima 4, 3, 3, 3 at a Petersen cap. The Python transition tests have a different scope. All markings are used through order 10 and eight fixed markings per graph at orders 12 and 14. They include all 2,187 eligible single-edge reductions and 1,648,853 individual lifts. A second run of the C++ implementation reproduced the independent log byte for byte.

See the [Python census](census.txt), [transition counts](binary.txt) and [C++ output](independent.txt). Exhaustion of the finite census does not prove a claim at arbitrary order.

## Manuscript consistency

The independent review was repeated after the Wagner example was corrected. A further editorial check compared the bilingual LaTeX and Word sources with the argument at [acac585](https://github.com/qqhgdkktu/cubic-matching/commit/acac5852d23edeb88c6795e098c9eca5e0114aec). The statements, indices, counts, diagram, table and references agree. The new numbering places the main bound at (1), the cut inequality at (2), the lifting inequality at (3) and the induction step at (4). The Lean modules, test code, inputs and numerical logs are unchanged.

The two A4 PDFs were typeset independently of the Word files using Tectonic 0.17.0. Both PDFs and both LibreOffice previews have six pages each. All 24 pages were inspected. The checks included the boxed bound, page headers, page numbers, five external link targets and the author metadata for Mikita Aharodni. Each Word edition contains four numbered equations and two inline expressions in Office Math. The Russian Word preview used Liberation Serif for Times New Roman. Pagination and line breaks may vary by reader. The English PDF uses Latin Modern and the Russian PDF uses Times New Roman.

[SHA-256 hashes](SHA256SUMS) identify the distributed manuscripts and their sources. The [build instructions](../manuscript/README.md) distinguish the PDF and Word production paths.
