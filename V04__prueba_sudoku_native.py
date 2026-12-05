import ctypes as C,json,time,statistics
from pathlib import Path
ROOT=Path(__file__).parent;lib=C.CDLL(str(ROOT/'libdecanta.so'))
P=C.POINTER(C.c_int);LL=C.POINTER(C.c_longlong)
lib.sudoku_solve.argtypes=[P,C.c_int,C.c_int,C.c_int,P,LL];lib.sudoku_solve.restype=C.c_int
lib.sudoku_verify.argtypes=[P,P,C.c_int];lib.sudoku_verify.restype=C.c_int
def arr(vals):return (C.c_int*len(vals))(*vals)
def run(groups):
 rows=[]
 for family,data in groups.items():
  for j,row in enumerate(data):
   p=row['puzzle'];a=arr([-1 if x in '.0' else int(x)-1 for x in p]);out=arr([0]*81);ref=arr([int(x)-1 for x in row['solution']]);st=(C.c_longlong*2)()
   assert lib.sudoku_verify(a,ref,1)==1
   def vtime():
    k=2000;t=time.perf_counter_ns();assert lib.sudoku_verify(a,ref,k)==k;return (time.perf_counter_ns()-t)/k/1e3
   v=min(vtime() for _ in range(3))
   results={}
   for mode in (0,1):
    for lim in (1,2):
     times=[];cpus=[]
     for _ in range(3):
      t=time.perf_counter_ns();cpu=time.process_time_ns();r=lib.sudoku_solve(a,lim,3000,mode,out,st);cpus.append((time.process_time_ns()-cpu)/1e3);times.append((time.perf_counter_ns()-t)/1e3)
      assert r==1 and list(out)==list(ref),(family,j,mode,lim,r,list(out),list(ref))
     results[f'{mode}/{lim}']=dict(us=statistics.median(times),cpu_us=statistics.median(cpus),nodes=st[0],branches=st[1])
   rows.append(dict(family=family,label=j,verify_us=v,**results))
  z=[x for x in rows if x['family']==family];print(family,len(z),'verify us',statistics.median(x['verify_us'] for x in z),flush=True)
  for mode in ('0/1','0/2','1/1','1/2'):
   print(mode,'med us',round(statistics.median(x[mode]['us'] for x in z),2),'med ratio',round(statistics.median(x[mode]['us']/x['verify_us'] for x in z),1),'max',round(max(x[mode]['us'] for x in z),2),'deduction',sum(x[mode]['branches']==0 for x in z),flush=True)
 return rows
if __name__=='__main__':
 d=json.load(open(ROOT/'sudokus.json'))
 legacy=json.load(open(ROOT/'sudoku_original.json'))
 d['Sudoku 17 pistas (muestra original 256)']=[{k:r[k] for k in ('puzzle','solution')} for r in legacy]
 rows=run(d);json.dump(rows,open(ROOT/'resultados_sudoku_native.json','w'),indent=2)
