from cociente import Quotient,rank_profile,ranges,vectorize,remap
from polinomios import *
from experimento import add_cases
from itertools import product,permutations
from random import Random
from pathlib import Path
import json
HERE=Path(__file__).parent;R=Random(20261205)
def verify(ps,w,pins={}):
    return w is not None and all(w[i]==x for i,x in pins.items()) and all(not evalp(p,sum(v<<i for i,v in enumerate(w))) for p in ps)
def solutions(n,ps):
    return tuple(x for x in range(1<<n) if all(not evalp(p,x) for p in ps))
def minimal_profile(n,sols,order):
    # Independent oracle: enumerate complete solutions and exact suffix languages.
    vals=[sum(((a>>v)&1)<<i for i,v in enumerate(order)) for a in sols];out=[]
    for i in range(n+1):
        m=(1<<i)-1;sets={}
        for a in vals:sets.setdefault(a&m,set()).add(a>>i)
        out.append(len({frozenset(s) for s in sets.values()}))
    return out
def check(n,ps,order,sols,queries):
    q=Quotient(n,ps,order,cap=100000,seconds=5)
    a,w=q.query(count=True);assert a==len(sols) and (not a or verify(ps,w))
    expected=minimal_profile(n,sols,q.order)
    got=[len(x) for x in q.layers]+[int(bool(sols))]
    assert got==expected,(n,got,expected,ps,order)
    for pins in queries:
        x=sum(all(a>>i&1==v for i,v in pins.items()) for a in sols)
        a,w=q.query(pins,count=True);assert a==x and (not a or verify(ps,w,pins))
    return q.stats
out=[];total_queries=0
# All 256 relations on 3 bits, all 6 orders and all 27 pin patterns.
rows=list(product((0,1),repeat=3))
patterns=[{i:v for i,v in enumerate(p) if v>=0} for p in product((-1,0,1),repeat=3)]
for m in range(256):
    ps=(table_anf((0,1,2),tuple(x for j,x in enumerate(rows) if m>>j&1)),)
    sols=solutions(3,ps);stats=[]
    for order in permutations(range(3)):
        stats.append(check(3,ps,order,sols,patterns));total_queries+=len(patterns)
    out.append(dict(family='all_relations_3',id=m,solutions=len(sols),orders=6,queries=162,stats=stats))
print('exhaustive',total_queries,flush=True)
# General polynomial systems with overlapping supports, multiple equations, inconsistent cases.
for j in range(320):
    n=R.randint(1,10);ps=[]
    for _ in range(R.randint(0,7)):
        p=set()
        for _ in range(R.randint(0,10)):
            m=sum(1<<v for v in R.sample(range(n),R.randint(0,min(n,5))))
            p.symmetric_difference_update((m,))
        ps.append(frozenset(p))
    ps=tuple(ps);sols=solutions(n,ps);pins=[{i:R.randrange(2) for i in R.sample(range(n),R.randrange(n+1))} for k in range(4)]
    st=[]
    for order in (tuple(range(n)),tuple(R.sample(range(n),n)),None):
        st.append(check(n,ps,order,sols,pins));total_queries+=len(pins)
    out.append(dict(family='mixed_anf',id=j,n=n,solutions=len(sols),orders=3,queries=12,stats=st))
    if j%80==79:print('mixed',j+1,flush=True)
# Old Boolean V7 controls including SAT, subset sum, nonograms; known exact counts.
v7=[]
for f,n,q,cs,c in add_cases():
    if q!=2:continue
    ps=from_system([(x.vs,x.allowed) for x in cs],())
    a=Quotient(n,ps);v,w=a.query(count=True);assert v==c and (not v or verify(ps,w))
    v7.append(dict(family=f,n=n,count=v,**a.stats))
print('TOTAL',len(out),sum(x['orders'] for x in out),'diagrams',total_queries,'queries',len(v7),'v7',flush=True)
(HERE/'resultados_validacion.json').write_text(json.dumps(dict(cases=out,queries=total_queries,v7=v7)))
