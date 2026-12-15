"""Read-only validation of examples via binary cycle incidence and cut bounds."""
import json,sys
from itertools import combinations
from pathlib import Path
from collections import Counter
D=Path(sys.argv[1])
def readg6(s):
    n=ord(s[0])-63
    bits=''.join(format(ord(x)-63,'06b') for x in s[1:])
    E={(u,v) for v in range(n) for u in range(v) if bits[u+v*(v-1)//2]=='1'}
    return n,E
def adjacency(V,E):
    A={v:set() for v in V}
    for x,y in E:
        assert x<y
        A[x].add(y); A[y].add(x)
    return A
def signatures(V,E):
    # Compute an arbitrary spanning tree and the binary cycle incidence
    # columns. No column zero iff there is no bridge.
    A=adjacency(V,E)
    root=min(V)
    T=set()
    paths={root:set()}
    stack=[root]
    while stack:
        u=stack.pop()
        for v in A[u]:
            if v not in paths:
                e=min(u,v),max(u,v); T.add(e)
                paths[v]=paths[u]|{e}
                stack.append(v)
    if len(paths)!=len(V): return {}
    labels={e:0 for e in E}
    for i,(u,v) in enumerate(sorted(E-T)):
        for edge in (paths[u]^paths[v])|{(u,v)}: labels[edge]|=1<<i
    return labels
def valid(V,E,M):
    if not M<=E or len({v for e in M for v in e})!=2*len(M):return False
    s=signatures(V,E-M)
    return bool(s) and min(s.values())>0
def cuts(V,E):
    assert all(len(q)==3 for q in adjacency(V,E).values())
    labels=signatures(V,E)
    inverse={s:e for e,s in labels.items()}
    assert len(E)==len(inverse) and 0 not in inverse
    cuts=[]
    for a,b in combinations(sorted(E),2):
        c=inverse.get(labels[a]^labels[b])
        if c is None or c<=b: continue
        A=adjacency(V,E-{a,b,c})
        stack=[a[0]]; seen={a[0]}
        while stack:
            x=stack.pop()
            stack.extend(A[x]-seen); seen.update(A[x])
        assert all((u in seen)!=(v in seen) for u,v in [a,b,c])
        if min(len(seen),len(V-seen))>1: cuts.append((seen,V-seen))
    return cuts
def ham(V,E):
    A=adjacency(V,E); root=min(V)
    def extend(x,left):
        if not left:return root in A[x]
        return any(extend(y,left-{y}) for y in A[x]&left)
    return extend(root,V-{root})
def cover(E,k):
    if not E:return True
    if not k:return False
    return any(cover({e for e in E if v not in e},k-1) for v in min(E))
def audit(n,E,M=None):
    V=set(range(n)); assert len(E)==3*n//2
    expected=9 if n==20 else (2*n+4)//5
    ck=cuts(V,E)
    if M is not None:assert valid(V,E,M) and len(M)==expected
    if n==10 or n==20:
        assert not ham(V,E)
    if n>=12:
        candidates=[A for both in ck for A in both if len(A)==9]
        pieces=[]
        seen=set()
        for A in candidates:
            capped={(u,v) if v in A and u in A else ((u if u in A else v),n)
                    for u,v in E if v in A or u in A}
            assert len(capped)==15
            if ham(A|{n},capped):
                assert n==18
                continue
            assert not seen&A; seen|=A; pieces.append(A)
        assert len(pieces)==n//10
        rest={e for e in E if seen.isdisjoint(e)}
        if n==12:assert len(rest)==3 and len(V-seen)==3
        else: assert cover(rest,expected-4*len(pieces))
    return Counter(tuple(sorted(map(len,pair))) for pair in ck)
rows=json.loads((D/'witnesses.json').read_text())
assert set(map(int,rows))==set(range(4,101,2))
lines=(D/'orders.g6').read_text().splitlines(); assert len(lines)==15
for key,w in rows.items():
    n=int(key); E=set(map(tuple,w['graph'])); M=set(map(tuple,w['matching']))
    assert len(E)==len(w['graph']) and len(M)==len(w['matching'])
    if n<=32: assert (n,E)==readg6(lines[(n-4)//2])
    if n==20:
        assert w["protected_edge"]==[0,1] and (0,1) in M
        avoiding=set(map(tuple,w["avoiding_matching"]))
        assert avoiding==M-{(0,1)} and valid(set(range(n)),E,avoiding)
        assert (n,E)==readg6((D/'exception.g6').read_text().splitlines()[0])
    cr=audit(n,E,M)
    print(n,len(M),'cut_sides',dict(cr))
P=set(map(tuple,rows['10']['graph']))
Ws=[set(q) for q in combinations(sorted(e for e in P if 0 not in e),4) if valid(set(range(10)),P,set(q))]
assert len(Ws)==12
print('P internal fours',len(Ws))
for row in (D/'exception.g6').read_text().splitlines():
    n,E=readg6(row); V=set(range(20)); assert n==20
    assert audit(n,E)==Counter({(9,11):2})
    blocks=[A for pair in cuts(V,E) for A in pair if len(A)==9]
    internal=[{e for e in E if set(e)<=A} for A in blocks]
    rest={e for e in E if not (set(e)&(blocks[0]|blocks[1]))}
    assert len(rest)==1
    choices=[]
    for A,I in zip(blocks,internal):
        capped=I|{(v,n) for v in A if len(adjacency(A,I)[v])==2}
        W=[set(q) for q in combinations(sorted(I),4) if valid(A|{n},capped,set(q))]
        assert len(W)==12
        choices.append(W)
    m8=[X|Y for X in choices[0] for Y in choices[1]]
    assert len(set(map(frozenset,m8)))==144
    assert all(valid(V,E,T) and valid(V,E,T|rest) for T in m8)
    assert set.intersection(*m8)==set()
    print('exception',row,'forced',rest,'eight and nine checked',len(m8))
for i,row in enumerate((D/'controls.g6').read_text().splitlines()):
    n,E=readg6(row); V=set(range(n)); cr=cuts(V,E)
    assert (ham(V,E))==(n in {6,20})
    print('control',n,Counter(tuple(sorted(map(len,p))) for p in cr))
    if n==22:assert audit(n,E)==Counter({(9,13):2})
