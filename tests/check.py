#!/usr/bin/env python3
"""Finite checks for removable matchings, using only the Python standard library.

The graph and matching loops are exhaustive on the supplied census. For marked
edge subsets see binary.py. These checks cover only finite inputs.
"""
import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path


CONNECTED = {4: 1, 6: 2, 8: 5, 10: 19, 12: 85, 14: 509}
THREE_CONNECTED = {4: 1, 6: 2, 8: 4, 10: 14, 12: 57, 14: 341}
FIXTURES = Path(__file__).with_name('fixtures')
counts = Counter()


def edge(u, v):
    return min(u, v), max(u, v)


def graph6(line):
    """The short graph6 format, upper triangle by columns."""
    n = ord(line[0]) - 63
    assert 4 <= n <= 14 and len(line) == 1 + (n * (n - 1) // 2 + 5) // 6
    assert all(63 <= ord(c) <= 126 for c in line)
    bits = ''.join(f'{ord(c) - 63:06b}' for c in line[1:])
    pairs = ((u, v) for v in range(n) for u in range(v))
    return tuple(sorted(e for e, b in zip(pairs, bits) if b == '1'))


def normalized(edges):
    """Renumber surviving vertices. Input edges must already be sorted."""
    ids = {x: i for i, x in enumerate(sorted({x for e in edges for x in e}))}
    return tuple((ids[u], ids[v]) for u, v in edges)


def adjacency(edges):
    n = max(max(e) for e in edges) + 1
    adj = [0] * n
    for u, v in edges:
        assert 0 <= u < v and not adj[u] & (1 << v)
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def connected(adj, live):
    """Search the graph induced by the vertices in a bit mask."""
    seen = frontier = live & -live
    while frontier:
        nxt = 0
        while frontier:
            bit = frontier & -frontier
            frontier -= bit
            nxt |= adj[bit.bit_length() - 1]
        frontier = nxt & live & ~seen
        seen |= frontier
    return seen == live


@lru_cache(maxsize=4096)
def three_connected(edges):
    adj = adjacency(edges)
    n = len(adj)
    assert n >= 4 and all(b.bit_count() == 3 for b in adj)
    live = (1 << n) - 1
    return all(connected(adj, live ^ (1 << u) ^ (1 << v))
               for u, v in combinations(range(n), 2))


@lru_cache(maxsize=4096)
def shores(edges):
    """One side per nontrivial 3-edge cut, with the smaller side first."""
    adj = adjacency(edges)
    n = len(adj)
    full = (1 << n) - 1
    boundary = bytearray(full + 1)
    result = []
    for side in range(1, full):
        bit = side & -side
        rest = side - bit
        boundary[side] = boundary[rest] + 3 - 2 * (adj[bit.bit_length()-1] & rest).bit_count()
        k = side.bit_count()
        if boundary[side] == 3 and 3 <= k <= n // 2 and (2*k < n or side & 1):
            result.append(frozenset(v for v in range(n) if side >> v & 1))
    return tuple(result)


@lru_cache(maxsize=256)
def matchings(edges):
    """Enumerate all matchings. Test 2-vertex-connectivity directly by DFS.

    The low-link articulation test operates on G-M, independently of any
    criterion involving edge cuts or the cubic reduction.
    """
    adj = adjacency(edges)
    n = len(adj)
    inc = [[] for _ in adj]
    for i, (u, v) in enumerate(edges):
        inc[u].append((i, v))
    chosen = []
    valid = []
    total = 0

    def two_connected():
        seen = [0] * n
        time = 0

        def visit(v, parent):
            nonlocal time
            time += 1
            seen[v] = low = time
            nbrs = adj[v]
            children = 0
            while nbrs:
                bit = nbrs & -nbrs
                nbrs -= bit
                x = bit.bit_length() - 1
                if x == parent:
                    continue
                if seen[x]:
                    low = min(low, seen[x])
                    continue
                children += 1
                child_low = visit(x, v)
                if child_low < 0 or (parent >= 0 and child_low >= seen[v]):
                    return -1
                low = min(low, child_low)
            return -1 if parent < 0 and children > 1 else low

        return visit(0, -1) > 0 and time == n

    def search(free):
        nonlocal total
        if not free:
            total += 1
            if two_connected():
                valid.append(tuple(chosen))
            return
        bit = free & -free
        u = bit.bit_length() - 1
        rest = free - bit
        search(rest)
        for i, v in inc[u]:
            vbit = 1 << v
            if rest & vbit:
                chosen.append(i)
                adj[u] ^= vbit
                adj[v] ^= bit
                search(rest - vbit)
                adj[u] ^= vbit
                adj[v] ^= bit
                chosen.pop()

    search((1 << n) - 1)
    return total, tuple(valid)


def cap(edges, side, crossing):
    """Present internal edge indices and removable matchings by cap state."""
    new = max(max(e) for e in edges) + 1
    mapped = {}
    for i, (u, v) in enumerate(edges):
        if u in side and v in side:
            mapped[u, v] = i
        elif i in crossing:
            mapped[u if u in side else v, new] = -1 - crossing.index(i)
    order = tuple(sorted(mapped))
    capped = normalized(order)
    assert three_connected(capped)
    states = [[] for _ in range(4)]
    for matching in matchings(capped)[1]:
        ids = [mapped[order[j]] for j in matching]
        state = max(0, -min(ids, default=0))
        states[state].append(tuple(i for i in ids if i >= 0))
    assert all(states)
    return [i for i in mapped.values() if i >= 0], states


def petersen():
    """Check the obstruction and all four boundary states of Petersen minus 0."""
    edges = tuple(sorted(edge(a, b) for i in range(5)
                         for a, b in ((i, (i+1) % 5), (i, i+5), (i+5, (i+2) % 5 + 5))))
    assert three_connected(edges)
    crossing = [i for i, e in enumerate(edges) if 0 in e]
    _, states = cap(edges, set(range(1, 10)), crossing)
    sizes = [max(map(len, state)) for state in states]
    assert sizes == [4, 3, 3, 3]
    assert max(map(len, matchings(edges)[1])) == 4
    witness = {(1, 2), (4, 9), (5, 7), (6, 8)}
    assert tuple(i for i, e in enumerate(edges) if e in witness) in matchings(edges)[1]
    print('Petersen minus a vertex: maximum internal deletions by state', sizes)


def run(n):
    rows = (FIXTURES / f'{n}.g6').read_text(encoding='ascii').splitlines()
    assert len(rows) == len(set(rows)) == CONNECTED[n]
    histogram = Counter()
    atoms = 0
    for row in rows:
        edges = graph6(row)
        assert ord(row[0]) - 63 == n and len(edges) == 3*n // 2
        assert connected(adjacency(edges), (1 << n) - 1)
        if not three_connected(edges):
            continue
        total, valid = matchings(edges)
        counts['matchings enumerated'] += total
        counts['2-removable matchings'] += len(valid)
        largest = max(map(len, valid))
        histogram[largest] += 1
        assert 3 * largest >= n + 2
        # Independently confirm one optimal witness by deleting each vertex.
        witness = next(f for f in valid if len(f) == largest)
        adj = adjacency([e for i, e in enumerate(edges) if i not in witness])
        assert all(connected(adj, ((1 << n) - 1) ^ (1 << v)) for v in range(n))
        assert 8 * largest >= 3 * n + 2
        if not shores(edges):
            atoms += 1
    assert sum(histogram.values()) == THREE_CONNECTED[n]
    print(f'{n:2d} {len(rows):6d} {sum(histogram.values()):6d} {atoms:6d}    '
          f'{dict(sorted(histogram.items()))}', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the assertions are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-n', type=int, choices=CONNECTED, default=14)
    limit = parser.parse_args().max_n
    petersen()
    print(' n   conn  3-conn  atoms    optimum: count')
    for order in CONNECTED:
        if order <= limit:
            run(order)
    for label, number in counts.items():
        print(f'{label}: {number}')
    print('All checks passed.')
