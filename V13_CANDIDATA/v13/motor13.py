"""Candidate adapter; leaves frozen V12 intact. Explicit Boolean CSP + CNF entrypoints.
For CNF, Hall certificates run before explicit table compilation (bounded arity).
"""
from itertools import product
from certificados import clean, hall_certificate, verify
from dependencias import enrich

def solve(n,cs,**kwargs):
    from motor12 import solve as old
    cs=tuple(cs)
    return old(n,enrich(n,cs),**kwargs)

def solve_cnf(n,clauses,*,arity_cap=12,**kwargs):
    cs=clean(n,clauses); p=hall_certificate(n,cs)
    if p is not None:
        if not verify(n,cs,p):raise AssertionError('invalid certificate')
        return 'unsat',0,None,{'route':'hall_farkas','certificate':p}
    tabs=[]
    for c in cs:
        if any(-x in c for x in c):continue
        vs=tuple(sorted({abs(x)-1 for x in c}))
        if len(vs)>arity_cap:return 'unknown',None,None,{'route':'arity_cap'}
        pos={v:i for i,v in enumerate(vs)}
        rows=tuple(r for r in range(1<<len(vs)) if any(((r>>pos[abs(x)-1])&1)==(x>0) for x in c))
        tabs.append((vs,rows))
    return solve(n,tabs,**kwargs)
