"""Exact-count validation of the new tuple-branch mechanism."""
from adaptativo import *
from decanta import *
from itertools import product
from random import Random
import json
from pathlib import Path
R=Random(777)
K=Knowledge();checks=0;tuple_decisions=0
for i in range(100):
    n=R.randrange(7,10);q=2
    vs=tuple(R.sample(range(n),7))
    ps=list(product(range(q),repeat=7))
    cs=[Constraint(vs,tuple(R.sample(ps,R.randint(2,8))))]
    for j in range(R.randrange(5)):
        v=tuple(R.sample(range(n),3))
        cs.append(Constraint(v,tuple(a for a in product(range(q),repeat=3) if R.random()<.8)))
    count=sum(verify(a,cs,n,q) for a in product(range(q),repeat=n))
    for strategy in ('variable','weighted','relation','adaptive'):
        # Do not share component results across strategies, in order to test decisions.
        x=solve(n,q,cs,2**n+1,Knowledge(),seconds=3,strategy=strategy)
        assert x['status']=='exact' and x['count']==count,(i,count,x)
        checks+=1;tuple_decisions+=x['relation_branches']
p=Path(__file__).resolve().parent
json.dump(dict(instances=100,strategy_checks=checks,relation_decisions=tuple_decisions),open(p/'verificacion_adaptativo.json','w'),indent=2)
print('passed',checks,'checks',tuple_decisions,'relation decisions')
