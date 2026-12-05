"""Challenge V10's warm-chain benchmark using a simpler constructive algorithm.
Only the parity-of-adjacent-products family with sparse unary pins.
"""
from pathlib import Path
from random import Random
from time import perf_counter_ns
from statistics import median
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'decanta_v10'))
from cociente import Quotient
from consulta import Prepared
from polinomios import P
from residual import Budget
def direct(n,pins):
    """For a gap of >=4 unpinned positions: start all unpinned zero.
    If parity even, set inner two of a 4-cell free run to one, preserving
    boundaries and flipping exactly one adjacent product. No prior compilation.
    """
    w=[0]*n
    for i,v in pins.items():w[i]=v
    parity=sum(v & pins.get(i+1,0) for i,v in pins.items())&1
    if not parity:
        # Any gap of 4 zeros, so there are zero isolated endpoints.
        last=-1
        for i in sorted((*pins,n)):
            if i-last>=5:
                w[last+2]=w[last+3]=1;break
            last=i
        else:raise Budget('no four-cell free run')
    return 1,tuple(w)
def verify(w,pins):
    return all(w[i]==v for i,v in pins.items()) and sum(x&y for x,y in zip(w,w[1:]))%2==1
R=Random(3);rows=[]
for n in (128,512,2048,8192,16384):
    p=P(0,*((1<<i)|(1<<(i+1)) for i in range(n-1)))
    q=Quotient(n,(p,),tuple(range(n)),seconds=20)
    prep=Prepared(q);tr=[]
    for j in range(20):
        pins={i:R.randrange(2) for i in R.sample(range(n),4+j%7)}
        d=[];a=[];v=[]
        for k in range(9):
            t=perf_counter_ns();c,w=direct(n,pins);d.append(perf_counter_ns()-t);assert c and verify(w,pins)
            t=perf_counter_ns();b,z=prep.query(pins);a.append(perf_counter_ns()-t);assert b and verify(z,pins)
            t=perf_counter_ns();assert verify(w,pins);v.append(perf_counter_ns()-t)
        tr.append(dict(direct_us=median(d)/1000,prepared_us=median(a)/1000,verify_us=median(v)/1000))
    row=dict(n=n,queries=tr,construction_seconds=q.stats['seconds'],preparation_seconds=prep.stats['seconds'],
             **{k:median(x[k] for x in tr) for k in tr[0]})
    rows.append(row);print(n,row['direct_us'],row['prepared_us'],row['verify_us'],flush=True)
(HERE/'velocidad.json').write_text(json.dumps(rows,indent=2))
