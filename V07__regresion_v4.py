"""Run against extracted V4 archive, after make libdecanta.so."""
import sys,json,time,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('v4',type=Path);args=p.parse_args()
sys.path.insert(0,str(args.v4.resolve()))
from experimento import add_cases
import planner
from decanta import Constraint,verify
res=[]
for i,(f,n,q,cs,e) in enumerate(add_cases()):
    cs=[Constraint(c.vs,c.allowed) for c in cs]
    t=time.perf_counter_ns();plan=planner.compile_plan(n,q,cs,1);pre=(time.perf_counter_ns()-t)/1000
    a=plan.solve(seconds=3)
    assert a['count']==int(bool(e)),(i,f,plan.kind,a['count'],e)
    assert not e or verify(a['witness'],cs,n,q)
    res.append(dict(id=i,family=f,kind=plan.kind,count_exists=a['count'],prepare_us=pre,kernel_us=a['kernel_us']))
    print(i,f,plan.kind,a['count'],flush=True)
(Path(__file__).parent/'resultados_v4_regression.json').write_text(json.dumps(res,indent=2))
