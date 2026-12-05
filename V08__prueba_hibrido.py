from hibrido import solve
from residual import verify,Budget
from experimento import add_cases
from escala import mixed,dp_path,path
from random import Random
from itertools import product
from pathlib import Path
from collections import Counter
import json
R=Random(17);HERE=Path(__file__).parent;out=[]
def go(f,n,q,t,e,x,**kw):
    try:
        (a,w),s=solve(n,q,t,e,**kw);assert a==x and (not a or verify(n,q,t,e,w))
        r=dict(family=f,n=n,count=a,status='ok',**s)
    except Budget:r=dict(family=f,n=n,status='budget',expected=x)
    out.append(r);return r
for f,n,q,cs,x in add_cases():go(f,n,q,[(c.vs,c.allowed) for c in cs],(),x)
for j in range(100):
    n=R.randint(2,9);t=[]
    for _ in range(R.randint(0,4)):
        vs=tuple(R.sample(range(n),R.randint(1,min(n,4))))
        a=tuple(w for w in product((0,1),repeat=len(vs)) if R.random()<.7);t.append((vs,a))
    e=tuple((R.randrange(1<<n),R.randrange(2)) for _ in range(R.randint(0,4)))
    x=sum(all(tuple(w[i] for i in vs) in a for vs,a in t) and all(sum(w[i] for i in range(n) if m>>i&1)%2==b for m,b in e) for w in product((0,1),repeat=n))
    go('independent_mixed',n,2,t,e,x)
# All cases forced to fallback by strict certificate cap; correctness retained.
for f,n,q,cs,x in add_cases():go('forced_fallback_'+f,n,q,[(c.vs,c.allowed) for c in cs],(),x,cap=1)
for n,core,free in [(128,12,8),(512,24,32),(1024,30,64),(2048,36,128)]:
    t,e,x=mixed(n,core,free);go('dense_mixed',n,2,t,e,x)
# Structure recovery on shuffled labels: baseline natural order loses narrow frontier.
for n in (24,96,384,1536):
    o=R.sample(range(n),n);t=[((o[i],o[i+1]),((0,0),(0,1),(1,0))) for i in range(n-1)]
    s=go('shuffled_path',n,2,t,(),dp_path(n,2,'fib',{}))
    assert s['status']=='ok' and s['certificate_peak']<=2
print('totals',len(out),Counter(x['status'] for x in out),Counter(x.get('route') for x in out),flush=True)
(HERE/'resultados_hibrido.json').write_text(json.dumps(out))
