from motor import solve
from polinomios import *
from pathlib import Path
import json
out=[]
for k in (128,256,512):
    n=4*k;ps=[]
    for i in range(k):
        x,y,z,w=(4*i+j for j in range(4))
        ps.append(var(z)^P((1<<x)|(1<<y)))
        ps.append(var(w)^var(z)^(var(4*(i-1)+3) if i else ZERO))
    ps.append(var(n-1)^ONE);expected=(4**k-2**k)//2
    row={'n':n}
    for b in (False,True):
        (c,w),s=solve(n,eqs=ps,seconds=15,batch=b);assert c==expected
        row['batch' if b else 'sequential']=s
    row['speedup']=row['sequential']['seconds']/row['batch']['seconds'];out.append(row)
    print(n,row['sequential']['seconds'],row['batch']['seconds'],row['speedup'],flush=True)
(Path(__file__).parent/'resultados_lotes.json').write_text(json.dumps(out,indent=2))
