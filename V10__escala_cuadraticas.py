"""Dense connected quadratic systems, exact independent formulas."""
from cuadraticas import one,count,system
from cociente import Quotient
from polinomios import P,evalp,Budget
from random import Random
from pathlib import Path
from time import perf_counter
from itertools import product
import json
R=Random(12);HERE=Path(__file__).parent;out=[]
def save(r):
    out.append(r);(HERE/'resultados_cuadraticas_escala.json').write_text(json.dumps(out));print(r['family'],r['n'],r.get('seconds'),r.get('status'),flush=True)
def pair_terms(k,yoffset,seed):
    rr=Random(seed)
    # Nonsingular triangular GF(2) matrix, with dense random off-diagonal part.
    # Every nonzero x defines a nonzero linear form on y.
    return [(1<<i)|(1<<(yoffset+j)) for i in range(k) for j in range(i,k) if i==j or rr.randrange(2)]
for k in (16,64,128,256,512,1024):
    n=2*k;p=P(0,*pair_terms(k,k,k));e=((1<<n)-(1<<k))//2
    t=perf_counter();a,w,st=one(n,p);dt=perf_counter()-t
    assert a==e and not evalp(p,sum(x<<i for i,x in enumerate(w))) and st['rank']==n
    row=dict(family='dense_full_rank_bilinear',n=n,terms=len(p),status='ok',seconds=dt,**st,answer_bits=a.bit_length(),blocked_order_minimum=(1<<k)-1)
    if k<=16:
        t=perf_counter()
        try:
            q=Quotient(n,(p,),tuple(range(n)),cap=200000,seconds=5);v,_=q.query(count=True);assert v==a;row['quotient']=dict(status='ok',seconds=perf_counter()-t,**{z:v for z,v in q.stats.items() if z!='seconds'})
        except Budget:row['quotient']=dict(status='budget',seconds=perf_counter()-t)
    save(row)
for k,m in ((8,2),(12,3),(16,4),(24,4),(24,6),(16,8),(8,10)):
    n=k*(m+1);ps=tuple(P(*pair_terms(k,k*(j+1),j+100),*([0] if j==0 else [])) for j in range(m))
    expected=((1<<k)-1)<<(m*(k-1))
    t=perf_counter()
    try:
        a,st=count(n,ps,seconds=15);assert a==expected
        r=dict(family='shared_input_quadratic_system',n=n,status='ok',count_bits=a.bit_length(),**st)
        if m<=4 and n<=80:
            a,w,info=system(n,ps,seconds=15);assert a==expected and all(not evalp(p,sum(x<<i for i,x in enumerate(w))) for p in ps);r['reconstruction']=info
        save(r)
    except Budget:save(dict(family='shared_input_quadratic_system',n=n,equations=m,status='budget',seconds=perf_counter()-t))
print('TOTAL',len(out),flush=True)
