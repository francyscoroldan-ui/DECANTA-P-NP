from estres import CASES,ROOT
from universal import solve,Knowledge
import json
K=Knowledge();rows=[]
for f,label,n,q,cs,e,o in CASES:
    v=solve(n,q,cs,1,K,seconds=3)
    if v['status']!='budget':assert v['count']==e,(label,v)
    print(f,label,v['method'],v['status'],round(v['ms'],2),v['detail'],flush=True)
    rows.append(dict(family=f,label=label,n=n,q=q,expected=e,oracle=o,**v))
json.dump(rows,open(ROOT/'resultados_v3_estres.json','w'),indent=2)
