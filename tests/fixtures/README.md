# Census and finite checks

The six graph6 files are output from [nauty 2.8.9](https://pallini.di.uniroma1.it/).
For the algorithms, see B. D. McKay and A. Piperno,
[Practical Graph Isomorphism, II](https://doi.org/10.1016/j.jsc.2013.09.003),
Journal of Symbolic Computation 60 (2014), 94–112.
Each row represents one connected simple cubic graph up to isomorphism.
The checker filters for 3-vertex-connectivity by deleting every pair of
vertices and testing reachability. No external package is needed to run it.

| Vertices | Connected | 3-connected | No essential 3-edge cut |
|---:|---:|---:|---:|
| 4 | 1 | 1 | 1 |
| 6 | 2 | 2 | 1 |
| 8 | 5 | 4 | 2 |
| 10 | 19 | 14 | 5 |
| 12 | 85 | 57 | 18 |
| 14 | 509 | 341 | 84 |
| Total | 621 | 419 | 111 |

We also compared each full list with the corresponding
[House of Graphs census](https://houseofgraphs.org/Cubic) after canonical
labelling. The six sorted lists agreed exactly.

## Run the checks

From the repository root, with Python 3.10 or later, run

```sh
python3 tests/check.py
```

For a shorter run use `python3 tests/check.py --max-n 12`. The script uses
assertions and rejects optimized Python mode.

* For every 3-connected input it enumerates all matchings. A low-link DFS
  tests connectivity and articulation points in each complement. For one
  largest removable matching per graph, a second algorithm deletes each
  vertex and checks connectivity by search.
* The Petersen check records optimal **internal** deletions for the four cap states.
* Run `python3 tests/binary.py` for the marked-edge theorem. It checks every
  nonempty marking on every filtered graph of order at most 10, and eight
  deterministic markings on each larger filtered graph. It evaluates both
  orientations of every essential cut and the single-edge reductions
  on graphs without such cuts of orders 8 through 14. For each of these
  reductions it also lifts each admissible matching of the child after
  discarding shortcuts, independently of the sampled markings.

The separate [C++20 implementation](../independent.cpp) recomputes
both marked-edge bounds exhaustively through order 14. It shares the
graph6 files and uses no Python code. The exact counts are in
[the output log](../../verification/independent.txt).

## Regenerate and cross-check the lists

The following optional commands run in a fresh temporary directory. They
require a C toolchain, Make, curl, and standard Unix utilities. The original
[source archive](https://pallini.di.uniroma1.it/nauty2_8_9.tar.gz) had SHA-256
`c97ab42bf48796a86a598bce3e9269047ca2b32c14fc23e07208a244fe52c4ee`.

```sh
set -eu
cd "$(mktemp -d)"
curl -fLO https://pallini.di.uniroma1.it/nauty2_8_9.tar.gz
tar -xzf nauty2_8_9.tar.gz
(cd nauty2_8_9 && ./configure && make geng labelg)
for n in 4 6 8 10 12 14; do
  nauty2_8_9/geng -cd3D3 "$n" > "$n.g6"
  id=$(printf '%02d' "$n")
  curl -fsSL "https://houseofgraphs.org/data/cubics/cub$id.g6" -o "house$n.g6"
  nauty2_8_9/labelg -q "$n.g6" | LC_ALL=C sort > "nauty$n.sorted"
  nauty2_8_9/labelg -q "house$n.g6" | LC_ALL=C sort > "house$n.sorted"
  cmp "nauty$n.sorted" "house$n.sorted"
done
```

The graph generation flags select connected graphs (`-c`) whose minimum
and maximum degrees are both three (`-d3D3`). Labelled bit strings can
differ between generators. Comparing sorted canonical forms removes that
dependence.
