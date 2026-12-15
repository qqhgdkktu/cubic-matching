"""Non-star examples of Theorem 11, including adjacent ports.

Replace each chosen vertex of a central Petersen graph by K3,3 minus
a vertex. The two unused vertices of its port class get their own
Petersen fragments. Transfer the central four deletions across ports.
"""
from itertools import combinations
import random

from verify_equality import P, W, adj, connected, edge, expand, feasible, vertices


def make(ports):
    E, M = set(P), set(W)
    leaf_ports = set()
    for i, v in enumerate(ports):
        neighbours = sorted(adj(E)[v])
        assert len(neighbours) == 3
        start = 10 + 5*i
        left = [start, start+1]
        right = [start+2, start+3, start+4]
        leaf_ports.update(left)
        E.update((a, b) for a in left for b in right)
        for u, y in zip(neighbours, right):
            old, new = edge(u, v), edge(u, y)
            E.remove(old)
            E.add(new)
            if old in M:
                M.remove(old)
                M.add(new)
    G, internal = expand(E, leaf_ports, random.Random(11))
    return G, M | internal


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Python assertions must be enabled')
    # One case for every pair of ports and one with no central vertex left.
    for ports in [*combinations(range(10), 2), tuple(range(10))]:
        E, M = make(ports)
        t = 1 + 2*len(ports)
        A = adj(E)
        assert len(vertices(E)) == 10*t and len(M) == 4*t
        assert all(len(s) == 3 for s in A.values()) and feasible(E, M)
        assert all(connected(A, set(p)) for p in combinations(A, 2))
    print('Theorem 11: 45 central port pairs at n=50 and all ten ports at n=210. Connectivity and witnesses verified.')
