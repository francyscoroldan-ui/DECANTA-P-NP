"""Nonlinear block outputs can have linear images without being linear functions."""
from motor import solve
from polinomios import P,Budget
from pathlib import Path
import json
out=[]
for k in (4,16,64,256,1024):
    n=4*k;ps=tuple(P(3<<(4*i),12<<(4*i)) for i in range(k))
    # (AND(x,y)=AND(z,w)): 3*3+1*1=10 choices independently per equation.
    (c,w),s=solve(n,eqs=ps,seconds=12);assert c==10**k
    assert s['blocks']['rank']==k and s['blocks']['peak']==2 and s['blocks']['exact_minimal_by_block_order']
    row=dict(n=n,k=k,expected_count_bits=c.bit_length(),bad_order_minimum_states=1<<k,**s);out.append(row)
    print(k,s['seconds'],s['blocks']['rank'],s['blocks']['rank_cut'],flush=True)
(Path(__file__).parent/'resultados_rango_alto.json').write_text(json.dumps(out,indent=2))
