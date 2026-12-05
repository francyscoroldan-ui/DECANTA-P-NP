from motor import solve
from polinomios import *
from bloques import solve_blocks
from experimento import add_cases
from hibrido import solve as v8
from itertools import product
from random import Random
from pathlib import Path
from time import perf_counter
from collections import Counter
import json
R=Random(20261205);HERE=Path(__file__).parent
def count(n,ps):
    return sum(all(not evalp(p,x) for p in ps) for x in range(1<<n))
def check(n,ps,e,**kw):
    (a,w),s=solve(n,eqs=ps,**kw)
    assert a==e,(n,ps,a,e,s)
    assert (w is not None)==bool(a)
    assert not a or all(not evalp(p,sum(v<<i for i,v in enumerate(w))) for p in ps)
    return dict(count=a,**s)
def main():
    out=[]
    # Exhaustive projection of all Boolean relations on 3 variables. Also count solve.
    allrows=list(product((0,1),repeat=3));projections=0;projection_systems=0
    for m in range(256):
        rows=tuple(a for i,a in enumerate(allrows) if m>>i&1);p=table_anf((0,1,2),rows)
        for v in range(3):
            q=project_one((p,),v)
            for a in range(8):
                if a>>v&1:continue
                assert all(not evalp(z,a) for z in q)==any(not evalp(p,a|(x<<v)) for x in (0,1))
                projections+=1
        rr=[check(3,(p,),len(rows),algebra=alg,lift_on=lo) for alg,lo in ((False,False),(True,False),(True,True))]
        out.append(dict(family='all_boolean_3',id=m,expected=len(rows),runs=rr))
    # Exhaustive pairs of arbitrary Boolean equations on two variables, project either variable.
    ps=[frozenset(m for m in range(4) if p>>m&1) for p in range(16)]
    for p,q in product(ps,repeat=2):
        for v in (0,1):
            r=project_one((p,q),v)
            for a in range(4):
                if a>>v&1:continue
                expected=any(not evalp(p,a|(x<<v)) and not evalp(q,a|(x<<v)) for x in (0,1))
                assert all(not evalp(z,a) for z in r)==expected
                projections+=1
            projection_systems+=1
    print('projection',projections,flush=True)
    # V7 regressions, Boolean handled by V9, other alphabets V8.
    for i,(f,n,q,cs,e) in enumerate(add_cases()):
        t=[(c.vs,c.allowed) for c in cs]
        if q!=2:
            (a,w),s=v8(n,q,t,());assert a==e;rr=[dict(count=a,route='v8_nonbinary',**{k:v for k,v in s.items() if k!='route'})]
        else:
            p=from_system(t,());rr=[check(n,p,e,algebra=alg,lift_on=lo) for alg,lo in ((False,False),(True,False),(True,True))]
        out.append(dict(family=f,id=i,expected=e,runs=rr));print('regression',i,f,e,flush=True)
    # Arbitrary sparse ANFs (including degree >2), not planted and not used to tune.
    for j in range(300):
        n=R.randint(1,9);ps=[]
        for _ in range(R.randint(0,6)):
            a=set()
            for _ in range(R.randint(0,8)):
                vs=R.sample(range(n),R.randint(0,min(4,n)));m=sum(1<<v for v in vs);a.symmetric_difference_update((m,))
            ps.append(frozenset(a))
        e=count(n,ps);rr=[check(n,tuple(ps),e,algebra=alg,lift_on=lo) for alg,lo in ((False,False),(True,False),(True,True))]
        out.append(dict(family='random_anf',id=j,n=n,expected=e,runs=rr))
        # Independently validate any returned low-degree consequences/replayed proof.
        ps=tuple(p for p in ps if p)
        if ps:
            more,proof,s=lift(ps,range(n),d=3)
            if proof is not None:assert not e
            else:
                for p in more:assert all(all(not evalp(q,x) for q in ps)==False or not evalp(p,x) for x in range(1<<n))
        if j%50==49:print('random',j+1,flush=True)
    # Full small proof: choose all quadratic polynomials of 3 vars, pairs.
    # Exhaustive truth test of projection on pairs for 2 vars above, random full systems here.
    (HERE/'resultados_validacion.json').write_text(json.dumps(dict(projection_checks=projections,projection_pair_orders=projection_systems,instances=out)))
    print('TOTAL',len(out),sum(len(r['runs']) for r in out),flush=True)
if __name__=='__main__':main()
