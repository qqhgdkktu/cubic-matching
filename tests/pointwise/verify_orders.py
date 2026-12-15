"""Generate witnesses for every even order from four to one hundred."""
import itertools as it
import json
from pathlib import Path
import random

from verify_equality import P, W, adj, connected, expand, feasible, graph6, vertices


def realize(n):
    rng = random.Random(385*n)
    if n == 4:
        return set(it.combinations(range(4),2)), {(0,1),(2,3)}
    if n == 10:
        return P,W
    if n in (12,20):
        base = set(it.combinations(range(4),2))
        Q = {0} if n == 12 else {0,1}
        # In the normalized order-20 row the old vertices 2,3 become 0,1.
        G, M = expand(base, Q, random.Random(n))
        assert feasible(G,M)
        return G, M | {(2,3)}
    q,k = divmod(n//2,5)
    t = q+k
    assert t>=3
    L = set(range(t))
    B = {(i,t+(i+s)%t) for i in L for s in [-1,0,1]}
    Q = set(range(q))
    H, X = expand(B,Q,rng)
    J = {(i,t+(i-1)%t) for i in L-Q}
    return H,X|J


def normal(E,M):
    names={x:i for i,x in enumerate(sorted(vertices(E)))}
    def convert(T):
        return sorted([names[u],names[v]] for u,v in T)
    return dict(graph=convert(E),matching=convert(M))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Python assertions must be enabled')
    data, lines = {},[]
    for n in range(4,101,2):
        E,M=realize(n)
        assert len(vertices(E))==n
        A=adj(E)
        assert all(len(s)==3 for s in A.values())
        assert all(connected(A,set(p)) for p in it.combinations(A,2))
        assert feasible(E,M)
        k = 9 if n==20 else (2*n+4)//5
        assert len(M)==k
        data[n]=normal(E,M)
        if n==20:
            assert [0,1] in data[n]['matching']
            data[n]['protected_edge']=[0,1]
            data[n]['avoiding_matching']=[e for e in data[n]['matching'] if e != [0,1]]
        if n<=32:
            lines.append(graph6(E))
    output=Path.cwd()
    (output/'witnesses.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    (output/'orders.g6').write_text('\n'.join(lines)+'\n')
    print(f'{len(data)} graphs, even orders 4..100, checked cubicity, all vertex pairs, matching and all single-vertex deletions after removing the matching.')
    print('n:matching', ' '.join(f'{n}:{len(data[n]["matching"])}' for n in range(4,43,2)))
