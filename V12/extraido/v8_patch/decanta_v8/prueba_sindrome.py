from sindrome import Syndrome,bases,column_form
from residual import verify,Engine,Budget
from itertools import product
from random import Random
from time import perf_counter,perf_counter_ns
from pathlib import Path
from statistics import median
import json
R=Random(20261206);HERE=Path(__file__).parent
out=[];cases=0
def save(row):
    out.append(row);(HERE/'resultados_sindrome.json').write_text(json.dumps(out));print(row['family'],row['n'],row.get('nodes'),row.get('status'),flush=True)
def brute(n,t,e,pins={}):
    return sum(all(w[i]==v for i,v in pins.items()) and all(tuple(w[i] for i in vs) in rows for vs,rows in t) and all(sum(w[i] for i in range(n) if a>>i&1)%2==b for a,b in e) for w in product((0,1),repeat=n))
# All 64 binary 2x3 matrices and four possible right-hand sides, every order.
n=3
for x in range(64):
    for rhs in range(4):
        e=((x&7,rhs&1),(x>>3,rhs>>1));expected=brute(n,[],e)
        for order in __import__('itertools').permutations(range(n)):
            s=Syndrome(n,[],e,order);c,w=s.query(count=True)
            assert c==expected and (not c or verify(n,2,[],e,w))
            # Test every pin pattern, including no pins.
            for p in product((-1,0,1),repeat=n):
                pins={i:v for i,v in enumerate(p) if v>=0};c,w=s.query(pins,count=True)
                assert c==brute(n,[],e,pins)
                assert not c or (verify(n,2,[],e,w) and all(w[i]==v for i,v in pins.items()))
                cases+=1
save(dict(family='exhaustive_2x3_matrices',n=3,systems=256,orders=6,queries=cases,status='ok'))
# Random mixed systems, unconditioned + new queries, brute force witness and full counts.
checks=0
for j in range(180):
    n=R.randint(3,9);t=[]
    for _ in range(R.randint(0,4)):
        vs=tuple(R.sample(range(n),R.randint(1,min(n,4))))
        rows=tuple(a for a in product((0,1),repeat=len(vs)) if R.random()<.65);t.append((vs,rows))
    e=tuple((R.randrange(1<<n),R.randrange(2)) for _ in range(R.randint(0,5)))
    order=R.sample(range(n),n);s=Syndrome(n,t,e,order)
    for pins in ({},{R.randrange(n):R.randrange(2)},{i:R.randrange(2) for i in R.sample(range(n),2)}):
        c,w=s.query(pins,count=True);ex=brute(n,t,e,pins);assert c==ex
        assert not c or verify(n,2,t,e,w) and all(w[i]==v for i,v in pins.items())
        checks+=1
save(dict(family='mixed_controls',n=9,systems=180,queries=checks,status='ok'))
# Infinite parity family; compare count to 2^(n-1), and arbitrary pins via formula.
for n in (16,64,256,1024,4096,16384):
    e=(((1<<n)-1,1),);s=Syndrome(n,[],e);c,w=s.query(count=True)
    assert c==1<<(n-1) and verify(n,2,[],e,w)
    result=dict(family='global_parity',n=n,status='ok',count_bits=c.bit_length(),**s.stats,naive_explicit_relation_rows_log2=n-1)
    queries=[]
    for j in range(10):
        pins={i:R.randrange(2) for i in R.sample(range(n),min(n,5+j))}
        remain=n-len(pins);expected=(1<<(remain-1)) if remain else int(sum(pins.values())%2==1)
        t=perf_counter_ns();c,w=s.query(pins,count=True);dt=(perf_counter_ns()-t)/1e3;assert c==expected
        assert not c or verify(n,2,[],e,w) and all(w[i]==x for i,x in pins.items())
        t=perf_counter_ns();a,w=s.query(pins);du=(perf_counter_ns()-t)/1e3;assert bool(a)==bool(expected)
        assert not a or verify(n,2,[],e,w) and all(w[i]==x for i,x in pins.items())
        queries.append(dict(count_us=dt,decision_us=du))
    result['queries']=queries;save(result)
# Path no adjacent ones plus global parity.
# independent 4-state DP: previous bit, current parity.
for n in (32,128,512,2048,8192):
    t=[((i,i+1),((0,0),(0,1),(1,0))) for i in range(n-1)];e=(((1<<n)-1,1),)
    a={(0,0):1}
    for i in range(n):
        nxt={}
        for (prev,p),c in a.items():
            for x in (0,1):
                if prev==x==1:continue
                k=(x,p^x);nxt[k]=nxt.get(k,0)+c
        a=nxt
    expect=sum(v for (prev,p),v in a.items() if p==1)
    s=Syndrome(n,t,e);c,w=s.query(count=True);assert c==expect and verify(n,2,t,e,w)
    save(dict(family='path_and_global_parity',n=n,status='ok',count_bits=c.bit_length(),**s.stats))
# Rank bottleneck: equality pairs separated vs interleaved.
for k in (4,8,12,16,20,64,128):
    n=2*k;eqs=tuple(((1<<i)|(1<<(k+i)),0) for i in range(k))
    order=[v for i in range(k) for v in (i,k+i)];s=Syndrome(n,[],eqs,order);c,w=s.query(count=True)
    assert c==1<<k and verify(n,2,[],eqs,w)
    col,b=column_form(n,eqs,list(range(n)));_,ds,rank=bases(col)
    assert max(ds)==k
    save(dict(family='rank_separation',n=n,status='ok',blocked_rank_cut=k,blocked_minimum_states=1<<k,**s.stats))
