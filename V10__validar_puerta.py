from puerta import solve,find
from polinomios import *
from random import Random
from pathlib import Path
import json
R=Random(29);out=[]
for i in range(240):
    n=R.randint(1,10);ps=[]
    for j in range(R.randint(1,4)):
        p=set()
        for z in range(R.randint(0,15)):
            m=sum(1<<v for v in R.sample(range(n),R.randint(0,min(n,5))));p.symmetric_difference_update((m,))
        ps.append(frozenset(p))
    e=sum(all(not evalp(p,x) for p in ps) for x in range(1<<n))
    a,w,s=solve(n,ps,max_cut=10);assert a==e
    out.append(dict(family='random',n=n,expected=e,**s))
for k,z in ((16,1),(64,1),(128,1),(256,1),(128,2),(128,4),(256,2)):
    # Parity of z selector bits times an invertible dense bilinear form.
    # Its value is 1 iff both factors are 1.
    m=[(1<<i)|(1<<(k+j)) for i in range(k) for j in range(i,k) if i==j or R.randrange(2)]
    p=P(0,*(a|(1<<(2*k+h)) for a in m for h in range(z)))
    n=2*k+z;e=(((1<<(2*k))-(1<<k))//2)<<(z-1)
    a,w,s=solve(n,(p,),seconds=15,max_cut=8);assert a==e and s['cut_size']==z
    out.append(dict(family='dense_cubic_control',n=n,terms=len(p),selectors=z,**s))
    print(n,len(p),s['cut_size'],s['seconds'],flush=True)
print('TOTAL',len(out),flush=True)
(Path(__file__).parent/'resultados_puerta.json').write_text(json.dumps(out))
