from motor10 import solve
from polinomios import *
from experimento import add_cases
from random import Random
from pathlib import Path
import json,collections
R=Random(15);rows=[]
for j in range(350):
    n=R.randrange(1,10);ps=[]
    for _ in range(R.randrange(1,8)):
        p=set()
        for _ in range(R.randrange(0,12)):
            m=sum(1<<v for v in R.sample(range(n),R.randrange(min(n,4)+1)));p.symmetric_difference_update((m,))
        ps.append(frozenset(p))
    e=sum(all(not evalp(p,x) for p in ps) for x in range(1<<n))
    (a,w),st=solve(n,ps);assert a==e;rows.append(dict(id=j,n=n,count=a,**st))
for f,n,q,cs,e in add_cases():
    if q!=2:continue
    ps=from_system([(x.vs,x.allowed) for x in cs],());(a,w),st=solve(n,ps);assert a==e
    rows.append(dict(family=f,n=n,count=a,**st))
print(len(rows),collections.Counter(x['route'] for x in rows),flush=True)
(Path(__file__).parent/'resultados_motor.json').write_text(json.dumps(rows))
