from cuadraticas import signed,one,count
from polinomios import P,evalp,bitids
from itertools import combinations
from random import Random
from pathlib import Path
import json
R=Random(20261205);HERE=Path(__file__).parent;checks=0;multi=0
# All quadratic functions of four variables (11 coefficients).
mons=[0]+[1<<i for i in range(4)]+[(1<<i)|(1<<j) for i,j in combinations(range(4),2)]
for b in range(1<<len(mons)):
    p=P(*(m for j,m in enumerate(mons) if b>>j&1))
    e=sum(not evalp(p,x) for x in range(16));s,st,_=signed(4,p);a,w,st2=one(4,p)
    assert s==2*e-16 and a==e
    assert (w is not None)==bool(e)
    if w:assert not evalp(p,sum(x<<i for i,x in enumerate(w)))
    checks+=1
for j in range(240):
    n=R.randint(1,10);mon=[0]+[1<<i for i in range(n)]+[(1<<i)|(1<<j) for i,j in combinations(range(n),2)]
    ps=tuple(P(*(m for m in mon if R.random()<.4)) for _ in range(R.randint(0,5)))
    e=sum(all(not evalp(p,x) for p in ps) for x in range(1<<n));a,st=count(n,ps);assert a==e
    multi+=1
print('quadratic exhaustive',checks,'systems',multi,flush=True)
(HERE/'resultados_cuadraticas_validacion.json').write_text(json.dumps(dict(single_functions=checks,mixed_systems=multi)))
