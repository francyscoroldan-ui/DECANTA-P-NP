import json,subprocess,time
from pathlib import Path
from universal import RunConstraint,verify_fast
ROOT=Path(__file__).parent;n,cs=json.load(open(ROOT/'caso_regular_2500.json'))
rules=[RunConstraint(tuple(vs),tuple(c)) for vs,c in cs]
txt=f'{n} {len(cs)}\n'+'\n'.join(' '.join(map(str,(len(vs),len(c),*vs,*c))) for vs,c in cs)+'\n'
t=time.perf_counter()
r=subprocess.run([str(ROOT/'regular_alt'),'20000','4'],input=txt,text=True,capture_output=True,check=True,timeout=21).stdout.splitlines()
st,nodes,checks,probes=map(int,r[0].split());w=list(map(int,r[1].split())) if st==1 else None
if w:assert verify_fast(w,rules,n,2)
assert st!=-1
out=dict(status=st,ms=(time.perf_counter()-t)*1000,nodes=nodes,checks=checks,probes=probes,witness=w,budget_ms=20000)
json.dump(out,open(ROOT/'resultado_regular_50_extendido.json','w'),indent=2);print({k:v for k,v in out.items() if k!='witness'},flush=True)
