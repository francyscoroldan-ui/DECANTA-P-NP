import nivel2 as b,subprocess,time,json
from universal import cnf
from decanta import verify
rows=[]
for n,k,d in [(300,3,4.25),(500,3,4.25),(800,3,4.25),(400,4,9.5)]:
    cs=b.sat(n,k,d);p=list(range(n));b.R.shuffle(p);cs=[b.Clause(tuple(p[v] for v in c.vs),c.signs) for c in cs];b.R.shuffle(cs)
    cls=cnf(n,cs);inp=f'p cnf {n} {len(cls)}\n'+'\n'.join(' '.join(map(str,c))+' 0' for c in cls)
    t=time.perf_counter();r=subprocess.run(['./local','3000'],input=inp,text=True,capture_output=True,check=True).stdout.splitlines()
    dt=(time.perf_counter()-t)*1000
    if r[0][0]=='1':assert verify(list(map(int,r[1].split())),cs,n,2)
    print(n,k,round(dt,2),r[0],flush=True);rows.append(dict(n=n,k=k,ms=dt,result=r[0]))
json.dump(rows,open('resultados_local_sat.json','w'),indent=2)
