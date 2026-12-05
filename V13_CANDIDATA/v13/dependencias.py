"""Discover semantic equalities from two explicit partial Boolean functions
on the same ordered inputs. Does not eliminate arbitrary functional gates.
V12 row bitmask convention. Returns source-derived redundant binary relations.
"""
from itertools import combinations
from collections import defaultdict

def identities(n, cs):
    byinputs=defaultdict(list)
    for i,(vs,rr) in enumerate(cs):
        if len(set(vs))!=len(vs) or any(v<0 or v>=n for v in vs):raise ValueError('scope')
        if any(r<0 or r>=1<<len(vs) for r in rr):raise ValueError('row')
        if not rr:continue
        for j,v in enumerate(vs):
            positions=sorted((k for k in range(len(vs)) if k!=j),key=lambda k:vs[k])
            inp=tuple(vs[k] for k in positions);mapping={};valid=True
            for r in rr:
                key=sum((r>>k&1)<<l for l,k in enumerate(positions));val=r>>j&1
                if key in mapping and mapping[key]!=val:valid=False;break
                mapping[key]=val
            if valid:byinputs[inp].append((i,v,mapping))
    eq=set(); conflict=False
    for fs in byinputs.values():
        for (_,u,a),(_,v,b) in combinations(fs,2):
            if u==v:continue
            common=a.keys() & b.keys()
            if not common:conflict=True;continue
            p={a[x]^b[x] for x in common}
            if len(p)==1: eq.add((min(u,v),max(u,v),next(iter(p))))
    return tuple(sorted(eq)),conflict

def enrich(n,cs):
    cs=tuple(cs); eq, conflict=identities(n,cs)
    if conflict:return cs+(((),()),)
    return cs+tuple(((u,v),(0,3) if p==0 else (1,2)) for u,v,p in eq)
