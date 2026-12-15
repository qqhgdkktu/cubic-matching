# Removable matchings in 3-connected cubic graphs

**Can one delete a matching of size at least (1/3 + ε)n from every sufficiently large 3-connected cubic graph and keep the graph 2-connected?**

**Yes. The preprint proves that ⌈2n/5⌉ deletions are always possible, even if one prescribed edge must stay.** This gives the largest possible $\varepsilon=1/15$ in [Chu–Fujita, Problem 5.2, p. 13](https://arxiv.org/pdf/2612.16664v1#page=13), with $N=4$. Without a prescribed edge the exact guarantee improves to nine at order 20. This is the only exceptional order.

**Mikita Aharodni** · 12 December 2026, revised 15 December 2026

**Status.** Research preprint for technical review. The proof is in the manuscript. It has not undergone journal peer review. [Lean 4](lean/README.md) checks induction on numerical reduction certificates. The graph reductions, the examples and the classification of equality are proved in the text. AI tools assisted in developing and checking the proofs, writing code and drafting the text.

| Edition | Read | Edit | Source |
|---|---|---|---|
| English | [PDF](paper/cubic-matching-en.pdf) | [Word](paper/cubic-matching-en.docx) | [LaTeX](manuscript/cubic-matching-en.tex) · [Text](manuscript/en.txt) |
| По-русски | [PDF](paper/cubic-matching-ru.pdf) | [Word](paper/cubic-matching-ru.docx) | [LaTeX](manuscript/cubic-matching-ru.tex) · [Текст](manuscript/ru.txt) |

[Exact values](#exact-values-and-equality) · [Proof outline](#proof-outline) · [Reproduction](#reproduction) · [Verification record](verification/REVIEW.md) · [Русское резюме](#русское-резюме)

## The result

A cubic graph has three edges at every vertex. A matching is a set of edges with no shared endpoints. It is **2-removable** if, after deleting all of its edges at once, the remaining graph stays connected even when any one vertex is removed.

Let $G$ be a finite simple 3-vertex-connected cubic graph of order $n$ and let $f$ be any edge. Theorem 1 gives a 2-removable matching $M$ with

$$
f\notin M,\qquad |M|\ge \left\lceil\frac{2n}{5}\right\rceil
= \left\lceil\left(\frac13+\frac1{15}\right)n\right\rceil.
$$

Equivalently, $G$ has a **2-connected spanning subgraph** containing $f$ with at most $\lfloor 11n/10\rfloor$ edges. The minimum degree condition forces the omitted edges to be a matching. In a connected subcubic graph on at least three vertices, a cut vertex forces a bridge. Thus the same result applies to the minimum cardinality 2-edge-connected spanning subgraph problem (2ECSS) on this class.

[Chu and Fujita, *Removable matchings in cubic graphs*, arXiv:2612.16664](https://arxiv.org/abs/2612.16664) prove a bound of $\lceil(n+2)/3\rceil$ for 2-connected cubic graphs. Their large extremal examples have two-edge cuts. Problem 5.2 assumes 3-connectivity and does not require the extra restriction on $f$. [Legault, Corollary 1](https://arxiv.org/pdf/1706.01609#page=3) gives $7n/6$ for the spanning problem. [Boyd, Iwata and Takazawa, §6.2](https://www.opt.mist.i.u-tokyo.ac.jp/~iwata/papers/BIT.pdf#page=16) discuss the lower bound of $11/10$ for the corresponding integrality gap.

**Unit costs.** In the cut relaxation, minimize $\sum_e x_e$ over $0\le x_e\le1$ with $x(\delta(W))\ge2$ for every nonempty proper vertex set $W$. Summing the singleton constraints gives a lower bound of $n$. The constant vector $x_e=2/3$ is feasible. Thus the fractional optimum is $n$, and the worst-case ratio of integral to fractional optima in this graph class is exactly $11/10$.

## Exact values and equality

Write $\mu(G)$ for the maximum size of a 2-removable matching in $G$. For each even $n\ge4$, let $A(n)$ be the minimum of $\mu(G)$ over the graphs in the question. For $B(n)$ minimize over both $G$ and an edge $f$ that must be kept. Theorem 8 determines both quantities.

| Order | All edges eligible, $A(n)$ | One edge protected, $B(n)$ |
|---|---:|---:|
| $n=20$ | 9 | 8 |
| Every other even $n\ge4$ | $\lceil 2n/5\rceil$ | $\lceil 2n/5\rceil$ |

The difference at 20 has a concrete explanation. Replace two vertices of $K_4$ by copies of the Petersen graph with one vertex removed. The edge between the two unchanged vertices belongs to **every one of the 144** optimal matchings. If that edge must be kept, eight deletions are best possible.

**Theorem 11** characterizes exact equality $5\mu(G)=2n$ before rounding. Take a tree whose nodes are Petersen graphs and simple 3-connected bipartite cubic graphs, with unlike types at the ends of each tree edge. Assign distinct vertices of each piece to its incident tree edges. In a bipartite piece use one whole colour class. At each join remove the two assigned vertices and pair their current neighbours by any bijection. A single Petersen graph is allowed.

Each Petersen piece contributes ten vertices to the final order. Each bipartite node has at least three neighbours, so a tree with exactly two Petersen pieces is impossible. This excludes equality at order 20. The construction in Section 8 realizes it at order 10 and every multiple of ten from 30 onwards.

Theorems 8 and 11 are proved without enumeration. A [separate computation](tests/pointwise/README.md) found that the example at order 20 is unique up to isomorphism among graphs in the class with an edge common to all size-nine solutions.

## Proof outline

Mark an arbitrary set $S$ of eligible edges in a simple 3-edge-connected cubic graph. Put $s=|S|$ and let $\mu(G,S)$ be the largest size of a 2-removable matching contained in $S$. Theorem 5 proves

$$
15\mu(G,S)\ge 4s.
$$

**Three-edge cuts.** Cap each shore of an essential three-edge cut by a vertex. There are four possible matching states at that vertex. Whether forcing a particular cut edge reduces the best internal cardinality on the first shore determines which copy gets its mark. Both the mark counts and the optima add exactly. We thank Hojin Chu for pointing out the reverse inequality in Lemma 3 and the relation to [Barahona and Mahjoub, §6](https://doi.org/10.1016/0012-365X(94)00255-H). The weighted cut identity does not assert a sharp approximation bound for arbitrary edge costs.

**Suppression and isolated edges.** In an atom, a graph with no essential three-edge cut, delete a suitable edge and suppress its endpoints. Leave both new edges unmarked. All essential three-edge cuts of the smaller graph separate these two new edges. They form a chain. Section 5 counts isolated edges in the subgraph of unmarked edges and accounts for losses at the caps, including the empty $K_4$ of Figure 2. Section 6 proves the induction. In the last cases a congruence modulo three turns a strict inequality into the required surplus.

**Keeping one edge.** With all edges marked the conclusion follows from $s=3n/2$. If only $f$ is unmarked, $s$ is not divisible by three. At least one atom in the decomposition has a mixed marking, since empty and full atoms have mark counts divisible by three. This gives $15\mu-4s\ge3$, which rounds up to four modulo three. The bound is unchanged.

**Sharpness.** Proposition 6 replaces one class of a bipartite prism by copies of the Petersen graph with a vertex removed. The resulting graphs have $10t$ vertices and maximum $4t$ for every even $t\ge4$. Proposition 7 explains how to realize the ratio of any single graph in the class at arbitrarily large orders.

The [first revision of 15 December](https://github.com/qqhgdkktu/cubic-matching/tree/c6db209e5d2bb4873df7cd61f17f0679184aba60) established the sharp coefficient. Sections 8 and 9 of the present revision determine the exact values at each order and characterize equality. The [12 December version](https://github.com/qqhgdkktu/cubic-matching/tree/d345d434189a8650c291694224adaf334c2cef4d) gave $\lceil(3n+2)/8\rceil$. Its shorter argument is retained in Sections 2–4 as a separate route to a positive answer.

## Reproduction

Run these commands from the repository root with [Lean 4.36.0](lean-toolchain), Python 3.10 or later and a C++20 compiler. The small census is [included](tests/fixtures/README.md). Python assertions must be enabled.

```sh
lean/check.sh
python3 tests/check.py
python3 tests/binary.py
python3 tests/weighted.py
python3 tests/sharp_example.py
c++ -std=c++20 -O3 tests/independent.cpp -o /tmp/cubic-check
/tmp/cubic-check tests/fixtures
shasum -a 256 -c verification/SHA256SUMS
```

| Check | Scope | Output |
|---|---|---|
| [Sharp.lean](lean/Sharp.lean) · [Cut.lean](lean/Cut.lean) | Conditional induction, cap counts, transfer, congruences, both final bounds | [Types and axiom audit](verification/lean.txt) |
| [Equality.lean](lean/Equality.lean) | Shore residues, rounding, charge and path counts under the hypotheses in Sections 8–9 | [Types and axiom audit](verification/lean.txt) |
| [Matching census](tests/check.py) | 419 graphs, 1,223,798 matchings, 913,087 feasible | [Census](verification/census.txt) |
| [Binary reductions](tests/binary.py) | All nonempty markings through order 10 and eight per graph at 12 and 14, with 1,648,853 individual lifts | [Transitions](verification/binary.txt) |
| [Weighted splits](tests/weighted.py) · [Petersen example](tests/sharp_example.py) | 5,904 oriented splits and two consecutive suppressions | [Weights](verification/weighted.txt) · [Example](verification/sharp-example.txt) |
| [C++ enumeration](tests/independent.cpp) | All 730,546,845 nonempty markings through order 14, including 181,051,746 mixed markings on atoms | [Enumeration](verification/independent.txt) |
| [Order 20 and equality](tests/pointwise/README.md) | Three searches on 396,150 eligible graphs, 49 examples through order 100 and tree constructions | [Pointwise checks](verification/pointwise.txt) |
| [Extended census](tests/two_fifths/README.md) | 6,339,157 eligible graphs through order 22, then selected families only | [Exact optima](verification/two-fifths.txt) |

To repeat the order-20 tests with nauty 2.8.9, follow the [input and tool requirements](tests/pointwise/README.md) and run

```sh
scratch=$(mktemp -d)
tests/pointwise/run.sh "$scratch" > "$scratch/actual.txt"
diff -u verification/pointwise.txt "$scratch/actual.txt"
```

The extended census requires external graph lists and nauty. See the [method, data sources and commands](tests/two_fifths/README.md). Completeness at order 22 relies on the [House of Graphs](https://houseofgraphs.org/Cubic) catalogue. The general graph bounds and classification are independent of these lists.

[Build the manuscripts](manuscript/README.md) · [SHA-256 checksums](verification/SHA256SUMS) · [Citation metadata](CITATION.cff)

## Русское резюме

В [задаче 5.2 Чу и Фудзиты](https://arxiv.org/pdf/2612.16664v1#page=13) спрашивается, можно ли в каждом достаточно большом простом 3-связном кубическом графе одновременно удалить паросочетание размера хотя бы $(1/3+\varepsilon)n$ и сохранить 2-вершинную связность.

В редакции от 15 декабря дано доказательство **точной оценки ⌈2n/5⌉** для всех $n\ge4$. Одно заранее заданное ребро можно сохранить. Подходят **ε = 1/15 и N = 4**. В разделе 7 построено бесконечное семейство графов, на которых увеличить коэффициент невозможно.

В теореме 8 определён точный гарантированный размер для каждого чётного порядка. Если одно заранее выбранное ребро требуется сохранить, ответ равен ⌈2n/5⌉ при всех порядках. Без этого условия единственное исключение возникает на 20 вершинах, где можно гарантировать девять удалений вместо восьми.

Теорема 11 описывает все графы, на которых максимум в точности равен $2n/5$ до округления. Они получаются склейками графов Петерсена и двудольных кубических графов по дереву. [Отдельный перебор](verification/pointwise.txt) выявил ровно один граф на 20 вершинах с ребром, общим для всех 144 допустимых паросочетаний размера девять. Этот вывод о единственности зависит от полноты списков.

[Препринт PDF](paper/cubic-matching-ru.pdf) · [Редактируемый Word](paper/cubic-matching-ru.docx) · [Код Lean](lean/Sharp.lean) · [Результаты перебора](verification/two-fifths.txt)

Автор препринта — Mikita Aharodni. Работа не проходила журнального рецензирования. В разработке и проверке доказательств, подготовке текста и программ использовался ИИ. Lean проверяет индукцию при заданных численных данных редукций. Для разделов 8 и 9 [новый модуль](lean/Equality.lean) проверяет арифметические следствия. Переход от графа к данным редукций, примеры точности и классификация обоснованы в тексте.
