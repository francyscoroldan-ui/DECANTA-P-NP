import json,subprocess,time,pathlib
from categorias import runs
p=pathlib.Path(__file__).parent
n,cs=json.load(open(p/'caso_regular_2500.json'));inp=f'{n} {len(cs)}\n'+''.join(' '.join(map(str,[len(v),len(c),*v,*c]))+'\n' for v,c in cs)
rows=[]
for mode in (5,6):
 t=time.perf_counter();o=subprocess.run([str(p/'nonogram6'),'12000',str(mode)],input=inp,text=True,capture_output=True,check=True,timeout=16);ms=(time.perf_counter()-t)*1000
 a=o.stdout.splitlines();st=list(map(int,a[0].split()));r=dict(mode=mode,status={0:'budget',1:'solved',-1:'unsat'}[st[0]],ms=ms,nodes=st[1],checks=st[2],probes=st[3],line_splits=st[4])
 if st[0]==1:
  w=list(map(int,a[1].split()));assert len(w)==n and all(runs([w[i] for i in v])==tuple(c) for v,c in cs)
  r.update(verified=True,witness=w)
 rows.append(r);(p/'resultados_nonogram6.json').write_text(json.dumps(rows,indent=2));print({k:v for k,v in r.items() if k!='witness'},flush=True)
 if st[0]==1:break
