"""Repeat all V3 cases by the same deterministic generators; measure cost
instead of merely hitting a time budget. No oracle values enter solver."""
import json,statistics,time,resource,sys,os,runpy
from pathlib import Path
import planner as p
import prueba as base
from decanta import verify
ROOT=Path(__file__).parent
rows=[];stage='original';K=None
def plan_bytes(x,seen=None):
    seen=set() if seen is None else seen
    if id(x) in seen:return 0
    seen.add(id(x))
    k=sys.getsizeof(x)
    import ctypes
    if isinstance(x,ctypes.Array):return k+ctypes.sizeof(x)
    if isinstance(x,dict):return k+sum(plan_bytes(a,seen)+plan_bytes(b,seen) for a,b in x.items())
    if isinstance(x,(tuple,list,set,frozenset)):return k+sum(plan_bytes(a,seen) for a in x)
    return k
def run_case(family,label,n,q,cs,expected,limit=1,oracle='constructed',target=None,knowledge=None):
    t=time.perf_counter_ns();c=time.process_time_ns()
    plan=p.compile_plan(n,q,cs,limit)
    compile_cpu=(time.process_time_ns()-c)/1e3;compile_us=(time.perf_counter_ns()-t)/1e3
    times=[];cpu=[];kernels=[];x=None
    for _ in range(5):
        t=time.perf_counter_ns();c=time.process_time_ns();x=plan.solve(3)
        cpu.append((time.process_time_ns()-c)/1e3);times.append((time.perf_counter_ns()-t)/1e3);kernels.append(x['kernel_us'])
        if x['status']!='budget':
            assert x['count']==expected,(stage,family,label,plan.kind,x['count'],expected)
            if target is not None:assert x['witness']==target,(family,label)
        if times[-1]>100000 or x['status']=='budget':break
    row=dict(stage=stage,family=family,label=label,n=n,q=q,constraints=len(cs),expected=expected,limit=limit,oracle=oracle,kind=plan.kind,compile_us=compile_us,compile_cpu_us=compile_cpu,cold_us=compile_us+times[0],warm_us=statistics.median(times),cpu_us=statistics.median(cpu),kernel_us=statistics.median(kernels),plan_bytes=plan_bytes((plan.args,plan.data)),rss_highwater_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,status=x['status'],count=x['count'],stats=x['stats'])
    row.update(p.verify_measure(plan,x))
    if 'verify_us' in row:
        row['ratio_kernel']=row['kernel_us']/row['verify_us'];row['ratio_warm']=row['warm_us']/row['verify_us'];row['ratio_cold']=row['cold_us']/row['verify_us'];row['ratio_cpu']=row['cpu_us']/row['verify_cpu_us']
    rows.append(row)
    print(stage,family,label,plan.kind,x['status'],round(row['cold_us']/1000,3),round(row['kernel_us']/1000,3),round(row['verify_us'],3) if 'verify_us'in row else '-',flush=True)
    json.dump(rows,open(ROOT/os.environ.get('DECANTA_OUTPUT','resultados_v4.json'),'w'),indent=2)
    return x

def repeat_original():
    global stage
    stage='original'
    base.trial=run_case
    base.small() # consumes exactly the same random stream, also checks old kernel
    base.sudoku_cases();base.sat();base.graph();base.exactcover();base.latin();base.nonograms();base.hamilton();base.subset();base.repeat_control()

def repeat_stress():
    global stage
    stage='stress_v2'
    from estres import CASES
    for f,l,n,q,cs,e,o in CASES:run_case(f,l,n,q,cs,e,1,o)

def repeat_level(level):
    global stage
    stage=f'nivel{level}'
    # Execute exact copied generators, replacing only measurement body
    # after their original permutation of variables and constraints.
    source=(ROOT/f'nivel{level}.py').read_text()
    a=source.index('    t=perf_counter();x=solve' if level==2 else '    x=solve(n,q,cs,1,K,seconds=3)')
    b=source.index('\ndef ',a)
    source=source[:a]+'''    x=run_case(f,label,n,q,cs,e,1,oracle)
    rows.append(x)
'''+source[b:]
    env=dict(__name__='__main__',__file__=str(ROOT/f'nivel{level}.py'),run_case=run_case)
    exec(compile(source,str(ROOT/f'nivel{level}.py'),'exec'),env)

if __name__=='__main__':
    repeat_original();repeat_stress();repeat_level(2);repeat_level(3)
    print('TOTAL',len(rows),sum(r['status']!='budget' for r in rows),flush=True)
