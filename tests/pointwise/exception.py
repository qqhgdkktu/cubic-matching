"""Reconstruct the order-20 exception and check 144 by two different counts."""
import itertools as it
from pathlib import Path
import random

from verify_equality import P, W, expand, feasible, graph6, adj, essential_cuts


def matchings(E, V, k, fixed=frozenset()):
    if len(V)<2*k:
        return
    if not k:
        yield fixed
        return
    x = max(V)
    free = V-{x}
    yield from matchings(E,free,k,fixed)
    for y in E[x]&free:
        yield from matchings(E,free-{y},k-1,fixed|{tuple(sorted([x,y]))})


def check(E, e):
    A=adj(E)
    assert e in E and len(A)==20
    assert not any(feasible(E,M) for M in matchings(A,set(A),10))
    valid=[M for M in matchings(A,set(A),9) if feasible(E,M)]
    assert len(valid)==len(set(valid))==144
    assert set.intersection(*(set(M) for M in valid))=={e}
    assert feasible(E,valid[0]-{e})
    print(f'order 20, mu=9, {len(valid)} feasible sets of size 9, intersection={e}, optimum avoiding this edge=8, cuts={essential_cuts(E)}')


def read(s):
    bits=''.join(format(ord(x)-63,'06b') for x in s[1:])
    n=ord(s[0])-63
    return {(i,j) for b,(i,j) in zip(bits,[(i,j) for j in range(n) for i in range(j)]) if b=='1'}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Python assertions must be enabled')
    root=Path.cwd()
    choices=[set(M) for M in it.combinations(sorted(e for e in P if 0 not in e),4) if feasible(P,set(M))]
    assert len(choices)==12 and W in choices
    print('Petersen: internal 4-sets feasible at cap 0 = 12. Product =',len(choices)**2)
    B=set(it.combinations(range(4),2))
    E,M=expand(B,{0,1},random.Random(20))
    assert feasible(E,M) and feasible(E,M|{(2,3)})
    # Use graph6 labelling in every reported intersection.
    assert graph6(E)==(root/'orders.g6').read_text().splitlines()[8]
    check(read(graph6(E)),(0,1))
    row=(root/'protected.log').read_text().splitlines()[0].split()[2]
    assert row==(root/'cycles.log').read_text().split()[0]
    C=read(row)
    assert graph6(C)==row
    check(C,(6,18))
    row2=(root/'second.log').read_text().splitlines()[0].split()[1].split('=')[1]
    D=read(row2)
    assert graph6(D)==row2
    check(D,(9,10))
    (root/'exception.g6').write_text(graph6(E)+'\n'+row+'\n'+row2+'\n')
