from cociente import Quotient
from cuadraticas import one,count
from polinomios import P,evalp,Budget,bitids
from random import Random
from itertools import combinations
from pathlib import Path
from time import perf_counter,perf_counter_ns
from math import comb
from statistics import median
import json,sys
sys.set_int_max_str_digits(0)
R=Random(20261205);HERE=Path(__file__).parent;out=[]
def save(row):
    out.append(row);(HERE/'resultados_escala.json').write_text(json.dumps(out));print(row['family'],row['n'],row.get('status'),row.get('peak_raw'),round(row.get('seconds',0),4),flush=True)
def ver(ps,w,pins={}):
    z=sum(x<<i for i,x in enumerate(w))
    return all(not evalp(p,z) for p in ps) and all(w[i]==x for i,x in pins.items())
def chain(n,pin,cycle=False):
    d={(x,x,0):1 for x in range(2) if pin.get(0,x)==x}
    for i in range(1,n):
        e={}
        for (a,prev,p),c in d.items():
            for x in range(2):
                if pin.get(i,x)==x:
                    k=(a,x,p^(prev&x));e[k]=e.get(k,0)+c
        d=e
    return sum(c for (a,x,p),c in d.items() if (p^((a&x) if cycle else 0))==1)
def grid(w,l):
    mons=[0]
    for c in range(l):
        for i in range(w):
            v=c*w+i
            if i:mons.append((1<<v)|(1<<(v-1)))
            if c:mons.append((1<<v)|(1<<(v-w)))
    return P(*mons)
def grid_oracle(w,l):
    d={(0,0):1};a=[(x&(x>>1)).bit_count()&1 for x in range(1<<w)]
    for col in range(l):
        e={}
        for (z,p),c in d.items():
            for x in range(1<<w):
                k=(x,p^a[x]^((z&x).bit_count()&1));e[k]=e.get(k,0)+c
        d=e
    return sum(c for (x,p),c in d.items() if p)
def dense_oracle(n,k):
    # Lucas theorem / direct binomial coefficient parity; count by weight modulo power of two.
    return sum(comb(n,j) for j in range(n+1) if comb(j,k)&1)
def trial(f,n,ps,expected,order=None,query_ref=None,**kw):
    start=perf_counter()
    try:
        a=Quotient(n,ps,order=order,**kw);c,w=a.query(count=True)
        assert c==expected and (not c or ver(ps,w)),(f,n,c,expected)
        row=dict(family=f,n=n,status='ok',count_bits=c.bit_length(),**a.stats)
        if query_ref:
            queries=[]
            for k in range(12):
                pins={i:R.randrange(2) for i in R.sample(range(n),min(n,3+k%7))};e=query_ref(pins)
                t=perf_counter_ns();c,w=a.query(pins,count=True);cu=(perf_counter_ns()-t)/1000;assert c==e and (not c or ver(ps,w,pins))
                t=perf_counter_ns();a1,w=a.query(pins,count=False);du=(perf_counter_ns()-t)/1000;assert bool(a1)==bool(e)
                z=dict(count_us=cu,decision_us=du)
                if w:
                    ts=[]
                    for j in range(5):
                        t=perf_counter_ns();assert ver(ps,w,pins);ts.append((perf_counter_ns()-t)/1000)
                    z.update(verify_us=median(ts),ratio=du/median(ts))
                queries.append(z)
            row['queries']=queries
        save(row)
    except Budget:save(dict(family=f,n=n,status='budget',seconds=perf_counter()-start))
# Connected path and cycle: V9's monomial-components are single large blocks.
for cycle in (False,True):
    for n in (32,128,512,2048,8192,16384):
        p=P(0,*((1<<i)|(1<<(i+1)) for i in range(n-1)))
        if cycle:p^=P(1|(1<<(n-1)))
        e=chain(n,{},cycle)
        trial('cycle' if cycle else 'path',n,(p,),e,tuple(range(n)),query_ref=(lambda p,n=n,c=cycle:chain(n,p,c)) if n in (128,2048,16384) else None,seconds=12)
# Grids of increasing width: connected interactions, no independent monomial components.
for w,l in ((2,256),(3,256),(4,128),(6,64),(8,32)):
    n=w*l;trial('grid_'+str(w),n,(grid(w,l),),grid_oracle(w,l),tuple(range(n)),cap=400000,seconds=12)
# Symmetric dense polynomial: complete interaction graph, tiny algebraic quotient.
for degree,ns in ((2,(32,64,128,256,512)),(3,(16,32,64,96))):
    for n in ns:
        p=P(0,*(sum(1<<i for i in vs) for vs in combinations(range(n),degree)))
        trial('symmetric_degree_'+str(degree),n,(p,),dense_oracle(n,degree),tuple(range(n)),rank_cap=2000000,seconds=12)
# Dense bilinear form with rank one despite many edges.
for k in (16,64,128,256):
    n=k*2;p=P(0,*((1<<i)|(1<<j) for i in range(k) for j in range(k,n)))
    trial('dense_bilinear',n,(p,),1<<(n-2),tuple(range(n)),seconds=12)
# Recover path with shuffled variable labels by graph-based structural order.
for n in (32,128,512,2048):
    o=R.sample(range(n),n);p=P(0,*((1<<a)|(1<<b) for a,b in zip(o,o[1:])))
    trial('shuffled_path',n,(p,),chain(n,{}),None,seconds=12)
print('TOTAL',len(out),flush=True)
