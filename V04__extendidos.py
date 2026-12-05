import planner as p,ctypes as C,json,time,statistics
from pathlib import Path
from nivel2 import sum_case
ROOT=Path(__file__).parent
ws,t=json.load(open(ROOT/'caso_suma_50.json'));n,cs=sum_case(ws,t);plan=p.compile_plan(n,2,cs,1)
t0=time.perf_counter_ns();c0=time.process_time_ns();x=plan.solve(30)
row=dict(status=x['status'],count=x['count'],kernel_us=x['kernel_us'],total_us=(time.perf_counter_ns()-t0)/1e3,cpu_us=(time.process_time_ns()-c0)/1e3,stats=x['stats'],memory_limit_mib=512)
if x['count']==1:row.update(p.verify_measure(plan,x))
print('extended sum',row,flush=True)
json.dump(row,open(ROOT/'resultado_extendido_suma.json','w'),indent=2)
n,cs=json.load(open(ROOT/'caso_regular_2500.json'));cs=[p.u.RunConstraint(tuple(v),tuple(c)) for v,c in cs];plan=p.compile_plan(n,2,cs,1)
t0=time.perf_counter_ns();c0=time.process_time_ns();x=plan.solve(20)
row=dict(status=x['status'],count=x['count'],kernel_us=x['kernel_us'],total_us=(time.perf_counter_ns()-t0)/1e3,cpu_us=(time.process_time_ns()-c0)/1e3,stats=x['stats'])
if x['count']==1:row.update(p.verify_measure(plan,x))
print('extended regular',row,flush=True);json.dump(row,open(ROOT/'resultado_extendido_regular.json','w'),indent=2)
