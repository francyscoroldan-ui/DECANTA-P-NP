"""Exact knowledge, structural scaling independent of random samples."""
from mdd import MDD,eq,Budget
from pathlib import Path
from time import perf_counter
import json
rows=[]
for k in (2,4,6,8,10,12,16,20,24,32,64,128):
    rules=[eq(i,k+i,2) for i in range(k)]
    row=dict(k=k,valid_assignments=2**k,blocked_frontier_exact=2**k)
    for name,order in [('interleaved',[x for i in range(k) for x in (i,k+i)]),('blocked',list(range(2*k)))]:
        if name=='blocked' and k>12:
            row[name]={'status':'analytical_only','reason':'exponential bound known, avoid unnecessary resource use'}
            continue
        t=perf_counter();m=MDD(2*k,2,order,cap=1000000,apply_cap=5000000)
        try:
            u=m.compile(rules);assert m.count(u)==2**k
            reachable=m.reachable(u);row[name]={'status':'ok','reachable':reachable,'allocated':len(m.nodes),'seconds':perf_counter()-t}
            assert reachable==(3*k+2 if name=='interleaved' else 3*(2**k)-1),(k,name,reachable)
        except Budget as e:row[name]={'status':'budget','reason':str(e)}
    rows.append(row)
    print(k,row,flush=True)
(Path(__file__).parent/'resultados_estructura.json').write_text(json.dumps(rows,indent=2))
