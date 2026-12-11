#!/usr/bin/env python3
"""Independent finite tests of the binary support estimates and single lifts.

Run with Python 3.10+ and no third-party packages. Masks encode positive edges.
All nonempty masks are checked through order 10. The larger orders use the
specified samples on the entire census and all eligible single-edge reductions.
"""
import argparse
from collections import Counter
from functools import lru_cache

from check import (CONNECTED, FIXTURES, THREE_CONNECTED, cap, edge, graph6,
                   matchings, normalized, shores, three_connected)


stats = Counter()


def masks(valid):
    return tuple(sum(1 << i for i in matching) for matching in valid)


def max_zeta(m, valid):
    """For each support, maximize cardinality over its removable submatchings.

    A removable matching stays removable after any of its edges are restored.
    Thus the maximum restricted cardinality equals the maximum binary weight.
    """
    table = bytearray(1 << m)
    for mask in valid:
        table[mask] = mask.bit_count()
    for i in range(m):
        bit = 1 << i
        for start in range(bit, len(table), 2 * bit):
            for x in range(start, start + bit):
                if table[x - bit] > table[x]:
                    table[x] = table[x - bit]
    return table


def zeros(edges, support):
    """0 = empty, 1 = matching, 2 = union of two matchings, 3 = other.

    In a simple graph, nonempty edges can be partitioned into two matchings
    exactly when their components are paths and even cycles.
    """
    remaining = ((1 << len(edges)) - 1) ^ support
    if not remaining:
        return 0
    adj = {}
    while remaining:
        bit = remaining & -remaining
        remaining -= bit
        u, v = edges[bit.bit_length() - 1]
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
        if len(adj[u]) > 2 or len(adj[v]) > 2:
            return 3
    if all(len(row) == 1 for row in adj.values()):
        return 1
    color = {}
    for vertex in adj:
        if vertex in color:
            continue
        color[vertex] = 0
        stack = [vertex]
        while stack:
            v = stack.pop()
            for u in adj[v]:
                if u not in color:
                    color[u] = 1 - color[v]
                    stack.append(u)
                elif color[u] == color[v]:
                    return 3
    return 2


def restriction(m, indices):
    """Project every m-bit parent support onto the given child positions."""
    bits = [0] * m
    for j, i in enumerate(indices):
        if i >= 0:
            bits[i] = 1 << j
    result = [0]
    for b in bits:
        result.extend([x | b for x in result])
    return result


def maximum(valid, support):
    return max((x & support).bit_count() for x in valid)


def samples(edges):
    """Fixed large-graph masks, including a matching and two disjoint classes."""
    full = (1 << len(edges)) - 1
    yield full
    yield 1
    yield full ^ 1
    for r in range(3):
        yield sum(1 << i for i in range(len(edges)) if i % 3 == r)
    used = 0
    for _ in range(2):
        touched = set()
        for i, e in enumerate(edges):
            if not (used >> i & 1) and touched.isdisjoint(e):
                used |= 1 << i
                touched.update(e)
        yield full ^ used


@lru_cache(maxsize=256)
def child_data(edges):
    valid = masks(matchings(edges)[1])
    table = max_zeta(len(edges), valid) if len(edges) <= 12 else None
    return valid, table


def delete_and_suppress(edges, i):
    u, v = edges[i]
    shortcuts = []
    for a, b in ((u, v), (v, u)):
        p, q = [x + y - a for x, y in edges if a in (x, y) and b not in (x, y)]
        shortcuts.append(edge(p, q))
    assert len({x for e in shortcuts for x in e}) == 4
    old = {e: k for k, e in enumerate(edges) if u not in e and v not in e}
    assert len(old) == len(edges) - 5 and not old.keys() & set(shortcuts)
    order = sorted(list(old) + shortcuts)
    child = normalized(order)
    assert three_connected(child)
    return child, tuple(old.get(e, -1) for e in order)


def single_steps(edges, valid, data, exhaustive):
    m = len(edges)
    full = (1 << m) - 1
    covered = set()
    lookup = set(valid)
    for i in range(m):
        child, source = delete_and_suppress(edges, i)
        child_masks, table = child_data(child)
        stats['single-edge reductions'] += 1
        restored = tuple(1 << k if k >= 0 else 0 for k in source)
        for matching in child_masks:
            lift = 1 << i
            while matching:
                bit = matching & -matching
                matching -= bit
                lift |= restored[bit.bit_length() - 1]
            assert lift in lookup
            stats['individual lifts'] += 1
        if exhaustive:
            project = restriction(m, source)
        for mask, (mu, kind) in data.items():
            if not mask >> i & 1:
                continue
            if exhaustive:
                smaller = project[mask]
                mu2 = table[smaller]
            else:
                smaller = sum(1 << j for j, k in enumerate(source) if k >= 0 and mask >> k & 1)
                mu2 = maximum(child_masks, smaller)
            loss = mask.bit_count() - smaller.bit_count()
            assert 1 <= loss <= 5 and mu >= mu2 + 1
            if kind in (0, 1):
                assert smaller and zeros(child, smaller) in (1, 2)
                assert 4 * mu2 - smaller.bit_count() >= 2
            # The weak case needs one positive edge next to a zero. The
            # strong case with incident zeros uses an edge next to two.
            if (mask == full or (kind in (1, 3) and loss <= 4)
                    or (kind == 2 and loss <= 3)):
                covered.add(mask)
            stats['exhaustive positive steps' if exhaustive else 'sampled positive steps'] += 1
    assert len(covered) == len(data)


def state_lookup(edges, part, cross, data, exhaustive):
    inside, states = cap(edges, part, cross)
    if exhaustive:
        local = {j: i for i, j in enumerate(inside)}
        tables = [max_zeta(len(inside), masks([[local[j] for j in f] for f in state]))
                  for state in states]
        values = list(zip(*tables))
        return [values[k] for k in restriction(len(edges), inside)], sum(1 << i for i in inside)
    families = [masks(state) for state in states]
    return ({k: tuple(maximum(f, k) for f in families) for k in data},
            sum(1 << i for i in inside))


def split_steps(edges, parts, data, exhaustive):
    vertices = frozenset(range(2 * len(edges) // 3))
    for part in parts:
        cross = [i for i, (u, v) in enumerate(edges) if (u in part) != (v in part)]
        left = state_lookup(edges, part, cross, data, exhaustive)
        right = state_lookup(edges, vertices - part, cross, data, exhaustive)
        for (first, lmask), (second, rmask) in ((left, right), (right, left)):
            for mask, (mu, kind) in data.items():
                a, b = first[mask], second[mask]
                sa = (mask & lmask).bit_count()
                sb = (mask & rmask).bit_count()
                if kind in (1, 2):
                    assert sa and sb
                m1, m2 = a[0], b[0]
                for j, i in enumerate(cross, 1):
                    w = (mask >> i) & 1
                    x = min(w, a[0] - a[j])
                    y = w - x
                    assert x in (0, 1) and y in (0, 1)
                    sa += x
                    sb += y
                    m1 = max(m1, a[j] + x)
                    m2 = max(m2, b[j] + y)
                assert m1 == a[0] and m1 + m2 == mu and sa + sb == mask.bit_count()
                assert (not sa or 4*m1 > sa) and (not sb or 4*m2 > sb)
                stats['exhaustive oriented splits' if exhaustive else 'sampled oriented splits'] += 1


def run(n):
    rows = (FIXTURES / f'{n}.g6').read_text(encoding='ascii').splitlines()
    assert len(rows) == len(set(rows)) == CONNECTED[n]
    exhaustive = n <= 10
    graphs = supports = strong = 0
    for line in rows:
        edges = graph6(line)
        assert ord(line[0]) - 63 == n and len(edges) == 3*n // 2
        if not three_connected(edges):
            continue
        graphs += 1
        valid = masks(matchings(edges)[1])
        if exhaustive:
            table = max_zeta(len(edges), valid)
            data = {x: (table[x], zeros(edges, x)) for x in range(1, len(table))}
            for x in samples(edges):
                assert table[x] == maximum(valid, x)
        else:
            data = {x: (maximum(valid, x), zeros(edges, x)) for x in samples(edges)}
        for mask, (mu, kind) in data.items():
            supports += 1
            gap = 4 * mu - mask.bit_count()
            assert gap >= 1, (line, mask, mu)
            if n >= 6 and kind in (1, 2):
                strong += 1
                assert gap >= 2, (line, mask, mu)
        parts = shores(edges)
        if parts:
            split_steps(edges, parts, data, exhaustive)
        elif n >= 8:
            single_steps(edges, valid, data, exhaustive)
    assert graphs == THREE_CONNECTED[n]
    print(f'{n:2d} {graphs:6d} {supports:10d} {strong:10d}   '
          f'{"all nonempty supports" if exhaustive else "selected supports"}', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the assertions are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-n', type=int, choices=CONNECTED, default=14)
    limit = parser.parse_args().max_n
    print(' n graphs   supports     strong   coverage')
    for order in CONNECTED:
        if order <= limit:
            run(order)
    for label, number in stats.items():
        print(f'{label}: {number}')
    print('All binary checks passed.')
