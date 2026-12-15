#!/usr/bin/env python3
"""Realize Sharp.Examples.petersenData using the paper's vertex labels."""
from check import cap, edge, matchings, normalized, shores, three_connected


def petersen():
    return {edge(a, b) for i in range(5) for a, b in
            ((i, (i+1) % 5), (i, i+5), (i+5, (i+2) % 5 + 5))}


def suppress(edges, marked, x, y):
    assert edge(x, y) in marked
    new = {e for e in edges if x not in e and y not in e}
    shortcuts = []
    for u, v in ((x, y), (y, x)):
        nbr = [sum(e) - u for e in edges if u in e and v not in e]
        shortcuts.append(edge(*nbr))
    assert len({v for e in shortcuts for v in e}) == 4
    assert not new.intersection(shortcuts)
    return new.union(shortcuts), new & marked


def inspect(edges, marked):
    order = tuple(sorted(edges))
    graph = normalized(order)
    assert three_connected(graph)
    value = max(sum(order[i] in marked for i in m) for m in matchings(graph)[1])
    deg = {v: sum(v in e for e in marked) for f in edges for v in f}
    isolated = {e for e in edges-marked if all(deg[v] == 2 for v in e)}
    ncuts = len(shores(graph))
    print(f'n={len(deg)} s={len(marked)} mu={value} isolated={sorted(isolated)} cuts={ncuts}')
    return len(marked), value, isolated, ncuts


def main():
    g = s = petersen()
    assert inspect(g, s) == (15, 4, set(), 0)
    g, s = suppress(g, s, 0, 5)
    assert inspect(g, s) == (10, 3, {(1, 4), (7, 8)}, 0)
    g, s = suppress(g, s, 1, 2)
    assert inspect(g, s) == (6, 2, {(4, 6)}, 1)
    edges = tuple(sorted(g))
    left, right = {4, 6, 9}, {3, 7, 8}
    boundary = [i for i, e in enumerate(edges) if len(left.intersection(e)) == 1]
    assert [edges[i] for i in boundary] == [(3, 4), (6, 8), (7, 9)]
    assert all(edges[i] in s for i in boundary)
    tables = []
    for side in (left, right):
        _, states = cap(edges, side, boundary)
        table = [max(sum(edges[i] in s for i in m) for m in state) for state in states]
        tables.append(table)
        print(f'side={sorted(side)} internal maxima={table}')
    assert tables == [[1, 1, 1, 0], [1, 0, 0, 1]]
    first = {edges[i] for j, i in enumerate(boundary) if tables[0][j+1] < tables[0][0]}
    assert first == {(7, 9)}
    assert s == {(4, 9), (6, 9), (3, 8), (3, 4), (6, 8), (7, 9)}
    print('The first cap receives only 79. Edge 46 loses two marks, on 34 and 68.')


if __name__ == '__main__':
    main()
