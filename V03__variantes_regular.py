import json,time,subprocess
from pathlib import Path
from universal import RunConstraint,verify_fast
ROOT=Path(__file__).parent
out=[]
for n in (1600,2500):
    nn,cs=json.load(open(ROOT/f'caso_regular_{n}.json'));assert nn==n
    rules=[RunConstraint(tuple(vs),tuple(c)) for vs,c in cs]
    txt=f'{n} {len(cs)}\n'+'\n'.join(' '.join(map(str,(len(vs),len(c),*vs,*c))) for vs,c in cs)+'\n'
    for mode in (1,2,3,4):
        t=time.perf_counter();r=subprocess.run([str(ROOT/'regular_alt'),'3000',str(mode)],input=txt,text=True,capture_output=True,check=True).stdout.splitlines()
        ms=(time.perf_counter()-t)*1000;st,nodes,checks,probes=map(int,r[0].split())
        w=list(map(int,r[1].split())) if st==1 else None
        if w:assert verify_fast(w,rules,n,2)
        assert st!=-1
        row=dict(n=n,mode=mode,ms=ms,status=st,nodes=nodes,checks=checks,probes=probes,witness=w);out.append(row)
        print({k:v for k,v in row.items() if k!='witness'},flush=True)
        json.dump(out,open(ROOT/'resultados_variantes_regular.json','w'),indent=2)
        if st==1:break
