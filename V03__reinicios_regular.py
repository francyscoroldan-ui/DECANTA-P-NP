import json,subprocess,time,random
from pathlib import Path
from universal import RunConstraint,verify_fast
ROOT=Path(__file__).parent;n,cs=json.load(open(ROOT/'caso_regular_2500.json'))
rules=[RunConstraint(tuple(vs),tuple(c)) for vs,c in cs];R=random.Random(6091);out=[]
for attempt in range(5):
    perm=list(range(n));R.shuffle(perm);rr=[([perm[v] for v in vs],c) for vs,c in cs];R.shuffle(rr)
    txt=f'{n} {len(rr)}\n'+'\n'.join(' '.join(map(str,(len(vs),len(c),*vs,*c))) for vs,c in rr)+'\n'
    t=time.perf_counter();r=subprocess.run([str(ROOT/'regular_alt'),'3000',str(4 if attempt<3 else 2)],input=txt,text=True,capture_output=True,check=True).stdout.splitlines()
    st,nodes,checks,probes=map(int,r[0].split());w=None
    if st==1:
        v=list(map(int,r[1].split()));w=[v[perm[i]] for i in range(n)];assert verify_fast(w,rules,n,2)
    assert st!=-1
    row=dict(attempt=attempt,status=st,ms=(time.perf_counter()-t)*1000,nodes=nodes,checks=checks,probes=probes,witness=w);out.append(row)
    print({k:v for k,v in row.items() if k!='witness'},flush=True)
    json.dump(out,open(ROOT/'resultados_reinicios_regular.json','w'),indent=2)
    if st==1:break
