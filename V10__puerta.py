"""Certified degree-reduction cut: condition a small set, solve quadratics exactly."""
from polinomios import *
from cuadraticas import one,count,system
from time import perf_counter
from collections import Counter
from motor import dense

def find(ps,cap=8):
    terms={m for p in ps for m in p if m.bit_count()>2};out=[]
    while terms:
        if len(out)>=cap:return None
        c=Counter()
        for m in terms:c.update(bitids(m))
        v=min(c,key=lambda v:(-c[v],v));out.append(v);b=1<<v
        terms={m&~b for m in terms if (m&~b).bit_count()>2}
    return tuple(out)

def solve(n,ps,cut=None,seconds=12,max_cut=8,max_eq=8):
    ps=tuple(ps);t=perf_counter();cut=find(ps,max_cut) if cut is None else tuple(cut)
    if cut is None:raise Budget('degree cut')
    active=tuple(i for i in range(n) if i not in cut);ids={v:i for i,v in enumerate(active)};k=len(active)
    # Verify that every surviving monomial is quadratic after fixing the cut.
    mask=sum(1<<i for i in cut)
    assert all((m&~mask).bit_count()<=2 for p in ps for m in p)
    total=0;witness=None;branches=0;active_count=0;first=None
    for z in range(1<<len(cut)):
        if perf_counter()-t>seconds:raise Budget('degree-cut time')
        sub=ps
        for j,v in enumerate(cut):sub=tuple(condition(p,v,z>>j&1) for p in sub)
        p=tuple(dense(v,ids) for v in sub);branches+=1
        if len(p)==1:
            a,w,_=one(k,p[0])
        else:
            a,_=count(k,p,max(0.01,seconds-(perf_counter()-t)),max_eq);w=None
        total+=a
        if a:
            active_count+=1
            if witness is None:
                if w is None:a0,w,_=system(k,p,max(0.01,seconds-(perf_counter()-t)),max_eq);assert a0==a
                full=[0]*n
                for v,x in zip(active,w):full[v]=x
                for j,v in enumerate(cut):full[v]=z>>j&1
                witness=tuple(full)
    if total:assert all(not evalp(p,sum(x<<i for i,x in enumerate(witness))) for p in ps)
    return total,witness,dict(cut_size=len(cut),branches=branches,positive_branches=active_count,remaining=k,seconds=perf_counter()-t)
