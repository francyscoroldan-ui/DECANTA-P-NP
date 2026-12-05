"""General local closure defects; ordered tuples with repetitions. Exact rational lower bounds."""
from itertools import product
from collections import Counter
from fractions import Fraction

def defects(rows,q,arity,f):
    if any(f((v,)*arity)!=v for v in range(q)):raise ValueError('not idempotent')
    rows=set(map(tuple,rows));edges=set()
    for a in product(rows,repeat=arity):
        if tuple(f(t) for t in zip(*a)) not in rows:
            edges.add(frozenset(j for j,t in enumerate(zip(*a)) if len(set(t))>1))
    return tuple(e for e in edges if not any(d<e for d in edges))

def lower_bounds(edges):
    """Disjoint packing and uniform feasible LP dual weights. Not the LP optimum."""
    edges=list(map(frozenset,edges))
    if any(not e for e in edges):raise ValueError('empty edge')
    if not edges:return 0,Fraction(0)
    used=set();p=0
    for e in sorted(edges,key=lambda e:(len(e),tuple(sorted(e)))):
        if not used&e:p+=1;used|=e
    degree=Counter(v for e in edges for v in e)
    return p,Fraction(len(edges),max(degree.values()))
