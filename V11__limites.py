from estructura import *
from pathlib import Path
from time import perf_counter
import json
HERE=Path(__file__).parent;out=[]
# Each untouched independent triple has exactly one true: violates all six classes.
# Equality edges link the triples; known witness picks first bit of each triple.
for m in (8,16,32,64,128):
    n=3*m;cs=[((3*i,3*i+1,3*i+2),(1,2,4)) for i in range(m)]
    cs.extend(((3*i,3*(i+1)),(0,3)) for i in range(m-1))
    w=sum(1<<(3*i) for i in range(m));assert verify(n,cs,w)
    assert best_cut(cs,4) is None
    status,z,st=solve(n,cs,k=4,adaptive=1)
    assert status=='unknown'
    out.append(dict(n=n,blocks=m,known_satisfiable=True,status=status,**st))
# Frustrated triangle for signed min-cut: every edge prefers unequal; no switching removes all frustrations.
from energia import switching,solve as energy
ps=((0,1,(1,0,0,1)),(1,2,(1,0,0,1)),(0,2,(1,0,0,1)))
s,cyc=switching(3,ps);assert s is None and set(cyc)=={0,1,2}
un=((0,0),)*3
v,w,st=energy(un,ps,k=0);assert v is None
v,w,st=energy(un,ps,k=1);assert v==1
out.append(dict(family='frustrated_triangle',minimum=1,cut=st))
(HERE/'resultados_limites.json').write_text(json.dumps(out,indent=2));print('limits',len(out),flush=True)
