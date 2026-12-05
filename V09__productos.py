"""Controlled toy multiplication circuits only, not cryptographic keys."""
from motor import solve
from polinomios import Budget,evalp,from_system
from itertools import product
from math import isqrt
from pathlib import Path
from time import perf_counter
import json
HERE=Path(__file__).parent
def circuit(k,N):
    n=0;t=[];e=[]
    def var():
        nonlocal n
        v=n;n+=1;return v
    def xor(vs,b):
        m=0
        for v in vs:m^=1<<v
        e.append((m,b))
    def rel(vs,pred):
        u=tuple(dict.fromkeys(vs));ix=[u.index(v) for v in vs]
        t.append((u,tuple(a for a in product((0,1),repeat=len(u)) if pred(*[a[j] for j in ix]))))
    P=[var() for _ in range(k)];Q=[var() for _ in range(k)];zero=var();xor([zero],0)
    for v in (P[0],P[-1],Q[0],Q[-1]):xor([v],1)
    acc=[zero]*(2*k)
    for i,q in enumerate(Q):
        row=[zero]*(2*k)
        for j,p in enumerate(P):
            z=var();rel((p,q,z),lambda a,b,c:(a&b)==c);row[i+j]=z
        carry=zero;out=[]
        for a,b in zip(acc,row):
            z=var();c=var();xor([a,b,carry,z],0)
            rel((a,b,carry,c),lambda x,y,z,v:(x+y+z>=2)==bool(v))
            out.append(z);carry=c
        xor([carry],0);acc=out
    for i,v in enumerate(acc):xor([v],N>>i&1)
    return n,t,e,P,Q
def prime(v):return v>1 and all(v%d for d in range(2,isqrt(v)+1))
out=[]
baseline=json.load(open('../v8/decanta_v8/resultados_productos.json')) if Path('../v8/decanta_v8/resultados_productos.json').exists() else []
for k in range(3,11):
    ps=[x for x in range(1<<(k-1),1<<k) if prime(x)]
    p,q=ps[0],ps[-1];N=p*q
    wanted=sum(1 for x in range((1<<(k-1))|1,1<<k,2) if N%x==0 and 1<<(k-1)<=N//x<1<<k and N//x%2)
    n,t,e,P,Q=circuit(k,N);eqs=from_system(t,e)
    row=dict(factor_bits=k,synthetic_N=N,variables=n,expected=wanted,runs=[])
    for seconds in ([1.5] if k<=7 else [1.5,5]):
        a=perf_counter()
        try:
            (c,w),s=solve(n,eqs=eqs,seconds=seconds,degree_cap=12)
            assert c==wanted
            if w:
                x=sum(w[v]<<i for i,v in enumerate(P));y=sum(w[v]<<i for i,v in enumerate(Q));assert x*y==N
                assert all(not evalp(p,sum(y<<j for j,y in enumerate(w))) for p in eqs)
            row['runs'].append(dict(budget_seconds=seconds,count=c,**s))
            if c:break
        except Budget:row['runs'].append(dict(budget_seconds=seconds,status='budget',seconds=perf_counter()-a))
    out.append(row);(HERE/'resultados_productos.json').write_text(json.dumps(out,indent=2));print(k,n,row['runs'][-1]['status'],round(row['runs'][-1]['seconds'],4),flush=True)
