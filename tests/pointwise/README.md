# Exact guarantees by order and the graphs on twenty vertices

Sections 8 and 9 of the [preprint](../../paper/cubic-matching-en.pdf) give proofs for every even order. The finite computations here test the constructions and establish one further observation. Up to isomorphism, exactly one simple 3-connected cubic graph on 20 vertices has an edge common to all its 2-removable matchings of size nine.

## Reproduction

Run from the repository root with Bash, nauty 2.8.9 (`geng` and `labelg` on `PATH`), a C++20 compiler, Python 3.10 or later with assertions enabled, `curl`, `shasum` and the usual Unix text utilities. The recorded run used Python 3.12.16. Use a dedicated scratch directory. The programs write their input lists, binaries, intermediate data and logs there.

```sh
scratch=$(mktemp -d)
tests/pointwise/run.sh "$scratch" > "$scratch/actual.txt"
diff -u verification/pointwise.txt "$scratch/actual.txt"
```

The [script](run.sh) generates the connected cubic graphs with `geng -qcd3D3 20` and downloads the [House of Graphs data](https://houseofgraphs.org/data/cubics/cub20.g6) (about 17 MB). Existing lists in the scratch directory are reused only after checking the [recorded digests](../two_fifths/inputs.sha256). The digests depend on the ordering and labelling. The two sorted lists of canonical forms from `labelg` must agree and contain no repeated rows.

## Three searches

* [check20.cpp](check20.cpp) tests 3-connectivity by deleting every vertex pair. It branches on the first free vertex to enumerate nine-edge matchings. A candidate is retained if its complement stays connected after each single-vertex deletion. The search stops as soon as the intersection of the retained matchings is empty.
* [second20.cpp](second20.cpp) uses the [extended census solver](../two_fifths/search.cpp) on the other list. It first seeks a perfect matching with connected complement. Restoring one deletion then yields a matching of size nine avoiding any specified edge. For each remaining graph it tests each of the 30 edges separately.
* [cycles.cpp](cycles.cpp) uses an eleven-dimensional binary cycle space. By cut–cycle orthogonality the basis columns must be distinct and nonzero for 3-edge-connectivity. In simple cubic graphs this suffices for 3-vertex-connectivity. After excluding Hamiltonian graphs, the program enumerates pairs of cycles that span all 20 vertices and use 21 edges in total in their union. Each such union is a theta graph, a subdivision of three parallel edges. Each complement must occur from exactly three unordered pairs. Its nine omitted edges give a matching.

| Quantity | Count |
|---|---:|
| Connected cubic graphs, up to isomorphism | 510,489 |
| 3-connected | 396,150 |
| 3-connected and Hamiltonian | 395,302 |
| 3-connected with optimum nine | 848 |
| 3-connected with optimum below nine | 0 |
| Size-nine solutions on the 848 representatives | 252,352 |
| Graphs with an edge in every size-nine solution | 1 |

The count of 252,352 uses distinct edge sets on one representative of each of the 848 isomorphism classes. No quotient by automorphisms is taken. The three searches agree where they overlap. Only the cycle-space program counts all these edge sets. Completeness depends on the input lists. See the [complete log](../../verification/pointwise.txt).

## Certificates and controls

The three rows of [exception.g6](exception.g6) describe the same graph with different labels. They come from the construction in Section 8, nauty and House of Graphs, respectively. Their common edges in the three labellings are (0,1), (6,18) and (9,10), with vertices numbered from zero. [exception.py](exception.py) checks all 144 optima in each labelling. Each of the two Petersen fragments contributes one of twelve internal matchings. Adding the edge joining the two unchanged vertices gives nine deletions. Keeping it permits at most eight.

[verify_orders.py](verify_orders.py) produces the [49 witnesses](witnesses.json) for even orders from 4 through 100. The graph and matching are arrays of endpoint pairs. The row at 20 also supplies a protected edge and an eight-edge matching avoiding it. [audit_witnesses.py](audit_witnesses.py) independently checks the witnesses using cycle incidence, three-edge cuts and the remaining vertex cover bounds. A separate exact search checks the examples through order 32.

[verify_equality.py](verify_equality.py) checks the shore residues in Proposition 9 and three controls. In particular a prism of order 20 passes the residue test vacuously, yet its optimum is ten. The order-22 example attains the rounded bound with a cut of sizes 9 and 13. [tree_cases.py](tree_cases.py) checks the construction in Theorem 11 for all 45 pairs of assigned vertices at a central Petersen graph (order 50), and for all ten vertices assigned at once (order 210). These tests check witnesses and connectivity. The necessity and sufficiency proof is in Section 9.
