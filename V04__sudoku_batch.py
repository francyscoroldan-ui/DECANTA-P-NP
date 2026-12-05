import planner as p,ctypes as C,json,time,statistics
from pathlib import Path
ROOT=Path(__file__).parent
B=p.bind('sudoku_batch',[p.P,p.I,p.I,p.I,p.P,p.P,p.I])
V=p.bind('sudoku_verify_batch',[p.P,p.P,p.I,p.I])
d=json.load(open(ROOT/'sudokus.json'))
old=json.load(open(ROOT/'sudoku_original.json'))
d['17 pistas original 256']=[{k:r[k] for k in ('puzzle','solution')} for r in old]
res={}
for f,rows in d.items():
 n=len(rows);g=p.arr((-1 if x in '0.' else int(x)-1) for r in rows for x in r['puzzle']);a=p.arr(int(x)-1 for r in rows for x in r['solution']);out=(p.I*(n*81))();co=(p.I*n)()
 def measure(fn,k):
  ts=[];cp=[]
  for _ in range(3):
   t=time.perf_counter_ns();c=time.process_time_ns();r=fn(k);cp.append((time.process_time_ns()-c)/k/n/1e3);ts.append((time.perf_counter_ns()-t)/k/n/1e3);assert r==n
  return statistics.median(ts),statistics.median(cp)
 v,vc=measure(lambda k:V(g,a,n,k),200);r=dict(n=n,verify_us=v,verify_cpu_us=vc)
 for mode in (0,1):
  for lim in (1,2):
   us,c=measure(lambda k:B(g,n,lim,mode,out,co,k),10)
   assert list(out)==list(a) and set(co)=={1}
   r[f'{mode}/{lim}']=dict(us=us,cpu_us=c,ratio=us/v)
 res[f]=r;print(f,r,flush=True)
json.dump(res,open(ROOT/'resultados_sudoku_batch.json','w'),indent=2)
