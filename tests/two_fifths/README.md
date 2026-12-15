# Testing the coefficient 2/5

Let $\mu(G)$ be the largest size of a matching whose simultaneous deletion
leaves a 2-vertex-connected graph. This computation tests
$5\mu(G)\ge 2|V(G)|$ for simple 3-vertex-connected cubic graphs. The
[run log](../../verification/two-fifths.txt) records the exact optima.
These are finite computational results. The general inequality does not
follow from them.

## Coverage

* **Orders 4 to 22.** Among 7,875,918 connected cubic inputs, 6,339,157
  passed the 3-connectivity test. Orders through 14 use the
  [repository lists](../fixtures/README.md). At 16, 18 and 20 the program
  uses nauty 2.8.9 and checks equality of the sorted canonical lists with
  the [House of Graphs cubic census](https://houseofgraphs.org/Cubic).
  Order 22 relies on that census alone for completeness.
* **Orders 26, 28 and 34.** We test two types of graphs. One has prescribed
  three-edge cuts from the substitutions below. The other uses the
  [House of Graphs snark lists](https://houseofgraphs.org/meta-directory/snarks)
  with cyclic edge connectivity at least four. The girth threshold is four
  at orders 26 and 28 and five at order 34. The row counts agree with
  [Brinkmann et al., Table 2](https://arxiv.org/pdf/1206.6690#page=8)
  and [Brinkmann and Van Overberghe, Table 1](https://arxiv.org/pdf/2603.17789#page=17).
  We use the catalogues' classification and test cubicity and connectivity
  directly. These lists cover only particular families at these orders.
* **Order 38.** All 231 unordered pairs in the unique order-22 minimizer
  are tested for the corollary below.
* **Order 42.** All 102 choices of a vertex in the three order-34 snarks
  attaining the minimum in their list are tested for the same corollary.

## Search and certificates

[The program](search.cpp) reads one graph6 row at a time. A depth-first
search for articulation vertices tests each graph with each vertex omitted.
An excluded graph must also exhibit a separating pair by direct reachability.
The matching search tries sizes in descending order. At a free vertex it
branches over every free neighbour and over leaving the vertex unmatched.
It prunes a branch only if too few free vertices remain. The first successful
size is optimal since every larger size has been exhausted.

For every accepted instance the program checks the recovered set of deleted
edges, its cardinality and the matching condition. It independently tests the
complement by deleting each vertex in turn and performing a flood fill.
This second test certifies feasibility. Optimality uses the exhaustive search
and, for substitutions, the identity below.

The log gives the input count and the number of eligible **base graphs**.
Each histogram entry gives a maximum size and its multiplicity. For a
substitution, the multiplicity counts choices of a base graph $H$ and a set
$Q$ of $q$ vertices. Different choices may produce isomorphic graphs.
When the minimum attains $\lceil 2n/5\rceil$ for $n\ge16$, the log includes
one graph6 base and a zero-based list of vertices to replace.

The four expanded examples at orders 26, 28, 34 and 38 are also supplied
in [graph6 format](tight.g6). A direct search on the expanded graphs,
independent of the substitution identity, gives maxima 11, 12, 14 and 16.
Each value attains the rounded bound $\lceil 2n/5\rceil$.

## Petersen substitutions

Write $P$ for the Petersen graph, $h=|V(H)|$ and $q=|Q|$. Replace each
vertex of $Q$ by $P-0$, attaching the old incident edges bijectively to the
three exposed ports. The resulting graph $G$ is simple, cubic and
3-connected by the joining argument in the [preprint](../../manuscript/cubic-matching-en.tex).
Write $\mu(H,S)$ for the same maximum when deletions are restricted to $S$.
Then

$$
|V(G)|=h+8q,\qquad \mu(G)=4q+\mu(H,E(H-Q)).
$$

Indeed, in a feasible complement each side of a fragment cut is connected.
Every component on one side would need at least two of the three cut edges.
Contracting the exterior therefore gives a bridgeless connected spanning
subgraph of $P$. The fragment and its boundary account for at most four
deletions, since $P$ has no Hamilton cycle. A boundary edge joining two
fragments can be counted twice, which preserves the upper bound. Contract
all fragments and restore all edges incident with $Q$. The remaining
deletions give a feasible matching in $E(H-Q)$.

Conversely, an optimum with these restricted edges retains every edge at
each replacement vertex. It lifts by the state-zero joining rule with the
four internal deletions $12,49,57,68$ in each copy of $P-0$. This proves
the identity for every choice of attachments, including adjacent vertices
of $Q$. The program constructs one such lift, taking replacement vertices
in increasing order and attaching their current neighbours in increasing
order to ports $1,4,5$. It verifies the witness on the expanded graph.

For example, replace two vertices in one part of $K_{3,3}$. The eligible
edges of the base form a three-edge star. A single edge is removable, so
the identity gives $\mu=9$ at order 22. The census finds exactly one
isomorphism class with this value.

**Finite corollary.** Suppose $H$ is an eligible base of order $h\le22$
or belongs to one of the three snark lists tested here. For every set $Q$,
the graph obtained by these simultaneous substitutions satisfies
$5\mu(G)\ge 2|V(G)|$.

To see this, put $r=h-2q$. We need
$\mu(H,E(H-Q))\ge\lceil 2r/5\rceil$. For $r\le0$ this is immediate.
For $r>0$ at least $3r/2$ edges remain eligible. The marked-edge inequality
$4\mu(H,S)\ge |S|+1$ from the preprint gives at least
$\lceil(3r+2)/8\rceil$. For even $r$ from 2 to 22 this suffices except
at $r=18$. Here the required maximum is at least eight.

* For $h=18$ this is the direct census minimum.
* For $h=20$ discard the edge at the forbidden vertex, if present, from
  a 2-removable matching of size at least nine.
* For $h=22$ discarding the edges incident with the forbidden pair costs
  at most two deletions. This suffices whenever $\mu(H)\ge10$.
  The unique exception with maximum nine was checked on all 231 pairs.
  Its restricted maxima were eight on 45 pairs and nine on 186 pairs.

For the snark lists it remains to consider $r\ge10$, since the marked-edge
bound covers smaller $r$. If $\mu(H)\ge h/2-1$, discarding at most $q$
edges leaves at least $r/2-1\ge 2r/5$. The only other cases in the lists
are three graphs of order 34 with maximum 15. For $Q$ empty this suffices.
For nonempty $Q$, choose one vertex of $Q$. The order-42 checks give 19
deletions for every single substitution, so a matching of size 15 in $H$
can avoid that vertex. Discarding at most $q-1$ other edges again leaves
at least $r/2-1$. The log identifies the three graphs by their one-based
row numbers in the file with the specified digest.

## Reproduction

Use Bash, a C++20 compiler, curl, gzip, shasum and the usual Unix text
utilities. Put nauty 2.8.9 `geng` and `labelg` on `PATH` as described in
the [fixture notes](../fixtures/README.md). From the repository root run

```sh
scratch=$(mktemp -d)
tests/two_fifths/run.sh "$scratch" > "$scratch/actual.txt"
diff -u verification/two-fifths.txt "$scratch/actual.txt"
```

The script downloads the external lists to the scratch directory and checks
the [SHA-256 digests](inputs.sha256) before using them. The directory can
be reused. For a short run at order 18 alone use

```sh
scratch=$(mktemp -d)
c++ -O3 -std=c++20 tests/two_fifths/search.cpp -o "$scratch/search"
geng -qcd3D3 18 > "$scratch/18.g6"
"$scratch/search" < "$scratch/18.g6"
"$scratch/search" --one < "$scratch/18.g6"
"$scratch/search" --two < "$scratch/18.g6"
```

Once compiled, the same executable checks the four expanded examples
without downloading any catalogue.

```sh
"$scratch/search" < tests/two_fifths/tight.g6
```
