from cociente import Quotient
from consulta import Prepared
from polinomios import P
from time import perf_counter_ns
from statistics import median
from random import Random
from pathlib import Path
import json
R=Random(3);out=[]
def ref(n,pins):
    states={(0,0):1}
    for i in range(n):
        ns={}
        for (prev,p),c in states.items():
            for x in (0,1):
                if pins.get(i,x)==x:
                    k=(x,p^(prev&x));ns[k]=ns.get(k,0)+c
        states=ns
    return sum(c for (x,p),c in states.items() if p)
def verify(w,pins):
    return all(w[i]==v for i,v in pins.items()) and sum(x&y for x,y in zip(w,w[1:]))%2==1
for n in (128,512,2048,8192,16384):
    ps=(P(0,*((1<<i)|(1<<(i+1)) for i in range(n-1))),)
    q=Quotient(n,ps,tuple(range(n)),seconds=12);prep=Prepared(q);rows=[]
    for j in range(20):
        pins={i:R.randrange(2) for i in R.sample(range(n),4+j%7)};expected=ref(n,pins)
        t=perf_counter_ns();c,w=q.query(pins,count=True);cnt=(perf_counter_ns()-t)/1000;assert c==expected and (not c or verify(w,pins))
        t=perf_counter_ns();a,w=prep.query(pins);fast=(perf_counter_ns()-t)/1000;assert bool(a)==bool(c) and (not a or verify(w,pins))
        t=perf_counter_ns();b,w0=q.query(pins);orig=(perf_counter_ns()-t)/1000;assert a==b and (not b or verify(w0,pins))
        times=[]
        for _ in range(7):
            t=perf_counter_ns();assert verify(w,pins);times.append((perf_counter_ns()-t)/1000)
        v=median(times);rows.append(dict(prepared_us=fast,ordinary_us=orig,verify_us=v,count_us=cnt,ratio=fast/v))
    r=dict(n=n,construction=q.stats['seconds'],preparation=prep.stats,queries=rows);out.append(r)
    print(n,prep.stats,median(x['ratio'] for x in rows),median(x['prepared_us'] for x in rows),median(x['ordinary_us'] for x in rows),flush=True)
(Path(__file__).parent/'resultados_consulta.json').write_text(json.dumps(out))
