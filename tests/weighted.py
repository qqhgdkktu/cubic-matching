#!/usr/bin/env python3
"""Compare the nonnegative weight split with direct optimization on each graph."""
from collections import Counter

from check import (CONNECTED, FIXTURES, THREE_CONNECTED, cap, graph6, matchings,
                   shores, three_connected)


def maximum(valid, weights):
    return max(sum(weights[i] for i in m) for m in valid)


def test(edges, w, stats):
    optimum = maximum(matchings(edges)[1], w)
    vertices = frozenset(range(2 * len(edges) // 3))
    for side in shores(edges):
        crossing = [i for i, (u, v) in enumerate(edges) if (u in side) != (v in side)]
        assert len(crossing) == 3
        sides = (side, vertices - side)
        a, b = ([maximum(group, w) for group in cap(edges, part, crossing)[1]]
                for part in sides)
        for left, right in ((a, b), (b, a)):
            weights = [0] + [w[i] for i in crossing]
            x = [min(wi, left[0] - ai) for wi, ai in zip(weights, left)]
            y = [wi - xi for wi, xi in zip(weights, x)]
            assert min(x + y) >= 0
            ml = max(ai + xi for ai, xi in zip(left, x))
            mr = max(bi + yi for bi, yi in zip(right, y))
            assert ml == left[0] and ml + mr == optimum
            stats['splits'] += 1
            stats['shared'] += sum(xi > 0 and yi > 0 for xi, yi in zip(x, y))


def main():
    stats = Counter()
    for n, count in CONNECTED.items():
        rows = (FIXTURES / f'{n}.g6').read_text().splitlines()
        assert len(rows) == count
        graphs = [edges for edges in map(graph6, rows) if three_connected(edges)]
        assert len(graphs) == THREE_CONNECTED[n]
        for edges in graphs:
            if not shores(edges):
                continue
            stats['graphs'] += 1
            stats['cuts'] += len(shores(edges))
            m = len(edges)
            for w in ([0] * m, [(7*i+2) % 11 for i in range(m)],
                      [(u+1)*(v+1) % 13 for u, v in edges],
                      [2**i for i in range(m)]):
                test(edges, w, stats)
    assert stats['splits'] == 8 * stats['cuts'] and stats['shared'] > 0
    print('Four integer weight vectors per graph with an essential cut, both orientations')
    print(' '.join(f'{k}={stats[k]}' for k in ('graphs', 'cuts', 'splits', 'shared')))


if __name__ == '__main__':
    main()
