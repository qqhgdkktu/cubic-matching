# Removable matchings in 3-connected cubic graphs

**Mikita Aharodni** · 12 December 2026 · Research note for technical review

**Can one delete a matching of size at least (1/3 + ε)n from every sufficiently large 3-connected cubic graph and keep the graph 2-connected?**

**Yes, according to the proof in this preprint.** The bound is **⌈(3n + 2)/8⌉** for every order n ≥ 4, so ε = 1/24 suffices. One prescribed edge can also be kept. This is a proposed solution to [Chu–Fujita, Problem 5.2, p. 13](https://arxiv.org/pdf/2612.16664v1#page=13), from *Removable matchings in cubic graphs* ([arXiv:2612.16664](https://arxiv.org/abs/2612.16664)).

**Status.** The preprint contains a general mathematical proof. It has not undergone journal peer review. The [Lean 4 formalization](lean/Kernel.lean) covers the induction on reduction data and several local lemmas. The passage from an arbitrary graph to those data is proved in the manuscript. Two computational checks share a graph census and use different matching and connectivity algorithms.

| Manuscript | Read | Edit | Source |
|---|---|---|---|
| English | [PDF](paper/cubic-matching-en.pdf) | [Word](paper/cubic-matching-en.docx) | [LaTeX](manuscript/cubic-matching-en.tex) · [Text](manuscript/en.txt) |
| По-русски | [PDF](paper/cubic-matching-ru.pdf) | [Word](paper/cubic-matching-ru.docx) | [LaTeX](manuscript/cubic-matching-ru.tex) · [Текст](manuscript/ru.txt) |

[Proof outline](#proof-outline) · [Lean and computation](#verification) · [Independent check](verification/REVIEW.md) · [Русское резюме](#русское-резюме)

## Statement and interpretation

A cubic graph has three edges at every vertex. A matching is a set of edges with no shared endpoints. It is **2-removable** if, after deleting all its edges at once, the graph remains connected even after any one vertex is deleted.

Let $G$ be a finite simple 3-vertex-connected cubic graph on $n$ vertices. Theorem 1 gives a 2-removable matching $M$ with

$$
|M| \ge \left\lceil\frac{3n+2}{8}\right\rceil
= \left\lceil\left(\frac13+\frac1{24}\right)n+\frac14\right\rceil.
$$

Equivalently, $G$ admits a **2-connected spanning subgraph** with at most $\lfloor(9n-2)/8\rfloor$ edges. In a connected subcubic graph on at least three vertices, a cut vertex forces a bridge. This explains the equivalent formulation in terms of a minimum 2-edge-connected spanning subgraph (2ECSS).

Chu and Fujita prove the bound $\lceil(n+2)/3\rceil$ for 2-connected cubic graphs, even with one prescribed edge excluded from the matching. Their large extremal examples have two-edge cuts. [Legault’s bound](https://arxiv.org/abs/1706.01609) of $7n/6$ for the spanning problem corresponds to a matching of size $n/3$. The present result uses the stronger connectivity assumption of Problem 5.2.

## Proof outline

Mark an arbitrary nonempty set $S$ of eligible edges. Put $s=|S|$ and let $\mu$ be the maximum size of a 2-removable matching contained in $S$. Theorem 2 proves the following statements together for simple 3-edge-connected cubic graphs.

1. For every nonempty marking, $4\mu\ge s+1$.
2. If $n\ge6$ and the unmarked edges form a nonempty union of two matchings, $4\mu\ge s+2$.

At an essential three-edge cut, cap each shore by a vertex. There are four possible matching states at that vertex. Whether forcing a particular cut edge reduces the best internal cardinality on the first shore determines which side gets its mark. The two mark counts add up exactly. If the second hypothesis holds, each odd shore has an internal mark, so the two applications of the first bound give the extra unit.

Without such a cut, delete a suitable marked edge and suppress its endpoints. Leave both new edges unmarked. A matching from the smaller graph lifts by adding the deleted edge. With every edge marked, this operation loses five marks for one selected edge. The two disjoint new edges put the smaller graph under the second bound, which supplies the missing unit.

Taking all edges marked gives Theorem 1. Leaving one edge unmarked gives the same estimate with that edge protected. At order four this follows directly from the perfect matchings of the complete graph.

**Limits.** The Petersen graph attains equality at order ten. Section 5 uses [Rosenfeld’s substitution](https://doi.org/10.1016/0012-365X(90)90133-3) to give an infinite family with maximum exactly $2n/5$. The optimal asymptotic coefficient is therefore in $[3/8,2/5]$. The proof makes no claim that either endpoint is optimal.

## Verification

Run the following commands at the repository root with [Lean 4.36.0](lean-toolchain), Python 3.10 or later and a C++20 compiler. The checks use the standard libraries and the included [graph6 files](tests/fixtures/README.md).

```sh
lean/check.sh
python3 tests/check.py
python3 tests/binary.py
c++ -std=c++20 -O3 tests/independent.cpp -o /tmp/cubic-check
/tmp/cubic-check tests/fixtures
```

| Check | Scope | Output |
|---|---|---|
| [Lean](lean/README.md) | Four-state transfer, cut inequalities, induction, constants | [Types and axiom audit](verification/lean.txt) |
| [Python census](tests/check.py) | 419 graphs, 1,223,798 matchings, 913,087 with 2-connected complements | [Census](verification/census.txt) |
| [Python reductions](tests/binary.py) | Every nonempty marking through order 10, eight per graph at 12 and 14, 2,187 single-edge reductions and 1,648,853 lifts | [Transitions](verification/binary.txt) |
| [Independent C++ enumeration](tests/independent.cpp) | All 730,546,845 nonempty markings through order 14, including 149,087,816 satisfying the second hypothesis | [Enumeration](verification/independent.txt) |

The enumeration counts marked subsets on one representative of each unlabelled graph. Subsets related by automorphisms of that representative are counted separately. The finite checks play no role in the general proof.

See the [manuscript build instructions](manuscript/README.md), [SHA-256 checksums](verification/SHA256SUMS) and [citation metadata](CITATION.cff). AI assistance was used in developing the proof, preparing the manuscripts and checking the argument. The [review record](verification/REVIEW.md) distinguishes the independent computational reproduction from formal and editorial checks.

## Русское резюме

В [задаче 5.2 Чу и Фудзиты](https://arxiv.org/pdf/2612.16664v1#page=13) спрашивается, можно ли в каждом достаточно большом 3-связном кубическом графе одновременно удалить паросочетание размера хотя бы (1/3 + ε)n и сохранить 2-вершинную связность.

В препринте дано доказательство оценки **⌈(3n + 2)/8⌉** при n ≥ 4. Подходит **ε = 1/24**. Результат сохраняется, даже если одно заранее заданное ребро удалять нельзя. Наилучший асимптотический коэффициент ограничен снизу числом 3/8 и сверху числом 2/5.

[Препринт PDF](paper/cubic-matching-ru.pdf) · [Редактируемый Word](paper/cubic-matching-ru.docx) · [Код Lean](lean/Kernel.lean) · [Результаты перебора](verification/independent.txt)

Автор препринта — Mikita Aharodni. В работе над доказательством и его проверкой использовался ИИ. Работа не проходила журнального рецензирования. Lean проверяет индукцию при наличии данных редукций. Существование таких редукций для произвольного графа обосновано в тексте. Независимый перебор охватил все непустые множества разрешённых рёбер на 419 графах до 14 вершин.
