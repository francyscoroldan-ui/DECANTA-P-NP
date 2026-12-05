"""Independent brute-force controls and V7 regression; never tune from answers."""
from residual import Engine,verify,Budget,bitids,parity
from experimento import add_cases
from itertools import product
from random import Random
from pathlib import Path
from time import perf_counter
from collections import Counter
import json
HERE=Path(__file__).parent
rng=Random(20261205)
def check(n,q,t,e,expected,opts):
    start=perf_counter()
    en=Engine(q,**opts)
    (count,w),stat=en.run(n,t,e)
    assert count==expected,(n,q,t,e,count,expected,opts)
    assert (w is not None)==(count>0)
    assert not count or verify(n,q,t,e,w),(n,q,w)
    return dict(count=count,seconds=perf_counter()-start,**stat)
def main():
    out=[]
    options=[dict(cache=c,split=s,affine=a,seconds=10) for c,s,a in product((False,True),repeat=3)]
    cases=add_cases()
    for i,(family,n,q,cs,x) in enumerate(cases):
        t=[(c.vs,c.allowed) for c in cs];results=[]
        for opt in options:results.append(dict(options=opt,**check(n,q,t,(),x,opt)))
        out.append(dict(id=i,family=family,n=n,q=q,expected=x,runs=results))
        print('V7',i,family,x,'ok',flush=True)
    # 240 new exact relational controls, including compact XOR/mixed constraints.
    for j in range(240):
        n=rng.randint(1,9);q=rng.choice([2,2,3]);tab=[]
        for _ in range(rng.randint(0,8)):
            vs=tuple(rng.sample(range(n),rng.randint(0,min(4,n))))
            allowed=tuple(a for a in product(range(q),repeat=len(vs)) if rng.random()<.65)
            tab.append((vs,allowed))
        e=tuple((rng.randrange(1<<n),rng.randrange(2)) for _ in range(rng.randint(0,7))) if q==2 and j%2==0 else ()
        # Reference raw enumeration; use exact predicate independent of solver.
        x=sum(all(tuple(w[i] for i in vs) in a for vs,a in tab) and all(sum(w[i] for i in range(n) if m>>i&1)%2==b for m,b in e) for w in product(range(q),repeat=n))
        results=[]
        for opt in options:
            if e and not opt['affine']:continue
            results.append(dict(options=opt,**check(n,q,tab,e,x,opt)))
        out.append(dict(id=40+j,family='mixed_random' if e else 'table_random',n=n,q=q,expected=x,runs=results))
        if j%40==39:print('independent',j+1,'okay',flush=True)
    # Exhaustively test ALL relations on 3 Boolean variables: 256 truth tables.
    rows=list(product((0,1),repeat=3))
    for m in range(256):
        a=tuple(r for i,r in enumerate(rows) if m>>i&1);t=[((0,1,2),a)]
        results=[dict(options=opt,**check(3,2,t,(),len(a),opt)) for opt in options if opt['affine']]
        out.append(dict(id=280+m,family='all_boolean_3',n=3,q=2,expected=len(a),runs=results))
    (HERE/'resultados_validacion.json').write_text(json.dumps(out))
    print('TOTAL',len(out),sum(len(r['runs']) for r in out),'validations',flush=True)
if __name__=='__main__':main()
