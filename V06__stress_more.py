import json,subprocess,time,pathlib,random,statistics
from categorias import runs
p=pathlib.Path(__file__).parent;R=random.Random(20261206)
n,cs=json.load(open(p/'caso_regular_2500.json'))
cases=[('historical_50',n,cs)]*3
for k in (50,55,60,62):
 w=[R.randrange(2) for _ in range(k*k)];u=[list(range(i*k,(i+1)*k)) for i in range(k)]+[list(range(i,k*k,k)) for i in range(k)]
 perm=list(range(k*k));R.shuffle(perm);cs=[([perm[i] for i in v],runs([w[i] for i in v])) for v in u];R.shuffle(cs)
 cases.append((f'new_{k}',k*k,cs))
out=[]
for f,n,cs in cases:
 inp=f'{n} {len(cs)}\n'+''.join(' '.join(map(str,[len(v),len(c),*v,*c]))+'\n' for v,c in cs)
 a=time.perf_counter();o=subprocess.run([str(p/'nonogram6'),'10000','5'],input=inp,text=True,capture_output=True,check=True,timeout=14);ms=(time.perf_counter()-a)*1000
 x=o.stdout.splitlines();st=list(map(int,x[0].split()));r=dict(case=f,n=n,status={0:'budget',1:'solved',-1:'unsat'}[st[0]],ms=ms,nodes=st[1],checks=st[2],probes=st[3],line_splits=st[4],rules=cs)
 if st[0]==1:
  w=list(map(int,x[1].split()));assert len(w)==n and all(runs([w[i] for i in v])==tuple(c) for v,c in cs);r.update(verified=True,witness=w)
 else:assert st[0]==0
 out.append(r);(p/'resultados_nonogram_stress.json').write_text(json.dumps(out,indent=2));print(f,r['status'],round(ms,2),st[1],flush=True)
