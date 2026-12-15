"""Tests for the equality restrictions in Section 9. Python 3.10+, standard library only."""
import itertools as it
import random
from collections import Counter
from pathlib import Path


def edge(x, y):
    assert x != y
    return tuple(sorted((x, y)))


def cycle(xs):
    return {edge(u, v) for u, v in zip(xs, xs[1:]+xs[:1])}


def vertices(E):
    return set(it.chain.from_iterable(E))


def adj(E):
    A = {v: set() for v in vertices(E)}
    for u, v in E:
        A[u].add(v)
        A[v].add(u)
    return A


def connected(A, banned):
    start = next(v for v in A if v not in banned)
    seen, todo = {start}, [start]
    while todo:
        v = todo.pop()
        for u in A[v]:
            if u not in banned and u not in seen:
                seen.add(u)
                todo.append(u)
    return len(seen) == len(A) - len(banned)


def feasible(E, M):
    if not M <= E or len(vertices(M)) != 2*len(M):
        return False
    A = adj(E-M)
    return vertices(E) == set(A) and all(connected(A, {v}) for v in A)


def essential_cuts(E):
    # For every two removed edges, find all bridges of the remainder.
    # Since edge connectivity is >=3, each resulting triple is a cut.
    A = {v: [] for v in vertices(E)}
    edges = sorted(E)
    for i, (u, v) in enumerate(edges):
        A[u].append((v, i))
        A[v].append((u, i))
    sizes = Counter()
    for i, j in it.combinations(range(len(edges)), 2):
        disc = {}
        def visit(v, parent):
            low = disc[v] = len(disc)
            count = 1
            for u, k in A[v]:
                if k in (i, j, parent):
                    continue
                if u in disc:
                    low = min(low, disc[u])
                    continue
                le, num = visit(u, k)
                count += num
                low = min(low, le)
                if k > j and le > disc[v] and 1 < num < len(A)-1:
                    sizes[tuple(sorted((num, len(A)-num)))] += 1
            return low, count
        assert visit(min(A), -1)[1] == len(A)
    return dict(sorted(sizes.items()))


P = cycle([0,1,2,3,4]) | cycle([5,7,9,6,8]) | {(i,i+5) for i in range(5)}
W = {(1,2),(4,9),(5,7),(6,8)}
assert feasible(P, W)
assert not any(feasible(P, set(m)) for m in it.combinations(P, 5))


def make_base(t, rng):
    # K_3,3 or K_4,4 minus a perfect matching, followed by joins to K_3,3.
    a = 3 if t%2 else 4
    L, R = set(range(a)), set(range(a, 2*a))
    E = {(i,j) for i in L for j in R if a == 3 or i+a != j}
    while len(L) < t:
        x = rng.choice(sorted(L))
        ports = sorted(adj(E)[x])
        E = {e for e in E if x not in e}
        k = max(vertices(E))+1
        L1, R1 = set(range(k, k+3)), set(range(k+3, k+5))
        rng.shuffle(ports)
        E |= {(i,j) for i in L1 for j in R1}
        E |= {edge(u,v) for u,v in zip(ports, sorted(L1))}
        L = (L-{x}) | L1
        R |= R1
    assert len(L) == len(R) == t and all(len(set(e)&L)==1 for e in E)
    return E, L


def expand(E, Q, rng):
    M = set()
    k = max(vertices(E))+1
    for v in sorted(Q):
        ports = sorted(adj(E)[v])
        assert len(ports)==3
        rng.shuffle(ports)
        E = {e for e in E if v not in e}
        E |= {(a+k,b+k) for a,b in P if a != 0}
        E |= {edge(x,k+y) for x,y in zip(ports,[1,4,5])}
        M |= {(a+k,b+k) for a,b in W}
        k += 10
    return E, M


def prism(t):
    return (cycle(list(range(t))) | cycle(list(range(t, 2*t))) |
            {(i,i+t) for i in range(t)})


def graph6(E):
    V = sorted(vertices(E))
    assert len(V) < 63
    bits = ''.join(str(int(edge(u,v) in E)) for i,v in enumerate(V) for u in V[:i])
    bits += '0' * (-len(bits)%6)
    return chr(len(V)+63)+''.join(chr(63+int(bits[i:i+6],2)) for i in range(0,len(bits),6))


def test(E, M, kind, expect):
    A = adj(E)
    n = len(A)
    assert all(len(nb)==3 for nb in A.values())
    assert all(connected(A, set(pair)) for pair in it.combinations(A, 2))
    assert feasible(E, M)
    sizes = essential_cuts(E)
    ok = all(sorted([a%10,b%10]) == [1,9] for a,b in sizes)
    assert ok == expect
    if kind == 'exact':
        assert 5*len(M) == 2*n
        assert n == 10 or sum(sizes.values()) >= n//10
    print(f'{kind:8} n={n:3} witness={len(M):2} cut_sizes={sizes} residues_pass={ok}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Python assertions must be enabled')
    rng = random.Random(261216664)
    test(P, W, 'exact', True)
    for t in range(3,11):
        E, L = make_base(t, rng)
        G, M = expand(E,L,rng)
        test(G,M,'exact',True)
    controls = []
    for t in [3,10]:
        E = prism(t)
        M = {(0,1),(t,t+1)} | {(i,i+t) for i in range(2,t)}
        test(E,M,'prism',t==10)
        controls.append(graph6(E))
    E,L = make_base(3,rng)
    G,M = expand(E,L-{0},rng)
    M.add(min(e for e in G if 0 in e))
    test(G,M,'rounded',False)
    controls.append(graph6(G))
    Path('controls.g6').write_text('\n'.join(controls)+'\n')
