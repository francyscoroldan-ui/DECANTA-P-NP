import json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ws,t=json.load(open(ROOT/'caso_suma_50.json'))
start=time.perf_counter()
r=subprocess.run([str(ROOT/'mitm_ext'),'30000'],input=f'{len(ws)} {t}\n'+' '.join(map(str,ws)),text=True,capture_output=True,timeout=32,check=True)
out=r.stdout.splitlines()
w=list(map(int,out[1].split())) if out[0]=='1' else None
if w is not None:assert sum(x*y for x,y in zip(w,ws))==t
x=dict(status={'1':'capped','0':'budget','-1':'exact'}[out[0]],witness=w,ms=(time.perf_counter()-start)*1000,memory_bound_mib=512,budget_ms=30000)
json.dump(x,open(ROOT/'resultado_suma_50_extendido.json','w'),indent=2);print({k:v for k,v in x.items() if k!='witness'},flush=True)
