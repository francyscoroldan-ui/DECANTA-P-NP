"""Analytically defined infinite families and held-out unary queries."""
from residual import Engine,verify,Budget
from frontera import Frontier
from experimento import add_cases
from pathlib import Path
from time import perf_counter,perf_counter_ns
from random import Random
from itertools import product
from statistics import median
from math import prod
import json
HERE=Path(__file__).parent
R=Random(20261205)
def bitsize(x):return x.bit_length()
def timed(fn):
    a=perf_counter();x=fn();return x,perf_counter()-a
def engine(n,q,t,e,c,**opt):
    en=Engine(q,**opt);a=perf_counter()
    try:
        (got,w),st=en.run(n,t,e);elapsed=perf_counter()-a
        assert c is None or got==c,(n,c,got)
        assert not got or verify(n,q,t,e,w)
        return dict(status='ok',seconds=elapsed,count=got,**st)
    except Budget:
        return dict(status='budget',seconds=perf_counter()-a,**dict(en.stats))
def front(n,q,t,c,order=None,**kw):
    a=perf_counter()
    try:
        f=Frontier(n,q,t,order,**kw);(got,w),qt=timed(lambda:f.query(count=True))
        assert c is None or got==c and (not got or verify(n,q,t,(),w)),(n,c,got)
        return f,dict(status='ok',count=got,count_seconds=qt,**f.stats)
    except Budget:return None,dict(status='budget',seconds=perf_counter()-a)
def path(n,q,typ):
    a=tuple(v for v in product(range(q),repeat=2) if (v!=(1,1) if typ=='fib' else v[0]!=v[1]))
    return [((i,i+1),a) for i in range(n-1)]
def dp_path(n,q,typ,pins):
    a=[int(0 not in pins or pins[0]==x) for x in range(q)]
    for i in range(1,n):
        a=[sum(a[y] for y in range(q) if ((x,y)!=(1,1) if typ=='fib' else x!=y)) if (i not in pins or pins[i]==x) else 0 for x in range(q)]
    return sum(a)
def mixed(n,core,free):
    # Core: independent clauses excluding all-0 on disjoint triples.
    # Auxiliary variables are defined by lower triangular GF(2) system.
    # All previous auxiliaries and any shared/free variables can enter each equation.
    tab=[((i,i+1,i+2),tuple(a for a in product((0,1),repeat=3) if any(a))) for i in range(0,core,3)]
    e=[]
    for i in range(core+free,n):
        mask=(1<<i)|R.getrandbits(i);e.append((mask,R.randrange(2)))
    return tab,e,7**(core//3)*2**free
def main():
    out=[]
    def save(row):
        out.append(row);(HERE/'resultados_escala.json').write_text(json.dumps(out));print(row['family'],row['n'],row.get('engine',{}).get('status'),row.get('frontier',{}).get('status'),flush=True)
    # V7 cold counts: frontier quotient independent implementation.
    for i,(family,n,q,cs,c) in enumerate(add_cases()):
        t=[(x.vs,x.allowed) for x in cs];f,st=front(n,q,t,c,cap=250000,seconds=4)
        save(dict(family='regression_'+family,n=n,case=i,expected=c,frontier=st))
    # Exact chains; recurrence depends only on mathematical rule.
    for typ,q in [('fib',2),('color',3)]:
        for n in (12,24,48,96,192,384,768,1536,4096):
            tab=path(n,q,typ);c=dp_path(n,q,typ,{})
            row=dict(family=typ,n=n,expected=c)
            if n<=24:row['no_cache']=engine(n,q,tab,(),c,cache=False,split=False,affine=False,limit=25000,seconds=2)
            if n<=768:row['engine']=engine(n,q,tab,(),c,cache=True,split=False,affine=False,limit=30000,seconds=6)
            f,row['frontier']=front(n,q,tab,c)
            if f:
                qq=[]
                for j in range(12):
                    pins={i:R.randrange(q) for i in R.sample(range(n),min(n,3+j%5))}
                    # Independent recurrence (no DAG or cached query).
                    ex=dp_path(n,q,typ,pins)
                    t=perf_counter_ns();got,w=f.query(pins,count=True);count_us=(perf_counter_ns()-t)/1e3
                    assert got==ex
                    if w:assert verify(n,q,tab,(),w) and all(w[i]==x for i,x in pins.items())
                    t=perf_counter_ns();a,w=f.query(pins,count=False);decision_us=(perf_counter_ns()-t)/1e3
                    assert bool(a)==bool(ex)
                    val=dict(exists=bool(a),count_us=count_us,decision_us=decision_us)
                    if a:
                        assert verify(n,q,tab,(),w) and all(w[i]==x for i,x in pins.items())
                        times=[]
                        for _ in range(5):
                            t=perf_counter_ns();ok=verify(n,q,tab,(),w) and all(w[i]==x for i,x in pins.items());times.append((perf_counter_ns()-t)/1e3);assert ok
                        v=median(times);val.update(verify_us=v,ratio=decision_us/v)
                    qq.append(val)
                row['queries']=qq
            save(row)
    # Independent repetition: one normalized triangle reusable any number of times.
    for k in (4,16,64,256,1024):
        n=3*k;tab=[((3*i+a,3*i+b),tuple((x,y) for x,y in product(range(3),repeat=2) if x!=y)) for i in range(k) for a,b in [(0,1),(0,2),(1,2)]]
        c=6**k;save(dict(family='triangles',n=n,expected=c,engine=engine(n,3,tab,(),c,seconds=10,affine=False),no_cache=engine(n,3,tab,(),c,cache=False,split=True,affine=False,seconds=10)))
    # Dense pure and mixed linear systems. Arbitrary row mixing is not needed for the rank proof.
    for n,core,free in [(32,0,0),(64,6,4),(128,12,8),(256,18,16),(512,24,32),(1024,30,64),(2048,36,128)]:
        t,e,c=mixed(n,core,free);r=engine(n,2,t,e,c,seconds=15,limit=100000)
        save(dict(family='affine_mixed',n=n,core=core,free=free,equations=len(e),expected=c,engine=r))
        # Contradiction on one core clause by adding 3 unary XORs setting it to zero.
        if core:
            r=engine(n,2,t,e+[(1<<i,0) for i in range(3)],0,seconds=15,limit=100000)
            save(dict(family='affine_mixed_unsat',n=n,core=core,expected=0,engine=r))
    # Bad ordering with exact lower bound, no expensive construction past cap.
    for k in (4,8,12,16,20,32,128):
        n=2*k;t=[((i,k+i),((0,0),(1,1))) for i in range(k)]
        f,a=front(n,2,t,2**k,[v for i in range(k) for v in (i,k+i)])
        _,b=front(n,2,t,2**k,cap=150000,seconds=4) if k<=20 else (None,{'status':'analytical_only'})
        save(dict(family='equality_order',n=n,k=k,expected=2**k,blocked_lower_bound=2**k,frontier=a,blocked=b))
    print('TOTAL',len(out),flush=True)
if __name__=='__main__':main()
