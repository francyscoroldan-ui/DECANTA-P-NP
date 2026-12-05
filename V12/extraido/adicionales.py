import random,itertools,json,sys
from pathlib import Path
from collections import Counter
from time import perf_counter
import motor12 as m,obstrucciones as o
from v11 import estructura as e
from correcciones_claude.proof_complexity import DPLL,php_cnf
from correcciones_claude.siggers import siggers_search
rng=random.Random(4212);res={}
# Generic idempotent ternary operations and fibers, with repeats and non-symmetry.
for trial in range(320):
    q=rng.choice((2,3));k=rng.choice((1,2,3));table={t:(t[0] if len(set(t))==1 else rng.randrange(q)) for t in itertools.product(range(q),repeat=3)};f=table.__getitem__
    R={t for t in itertools.product(range(q),repeat=k) if rng.random()<.45};H=o.defects(R,q,3,f)
    for mask in range(1<<k):
        B={j for j in range(k) if mask>>j&1};fibers={}
        for a in R:fibers.setdefault(tuple(a[j] for j in sorted(B)),set()).add(tuple(a[j] for j in range(k) if j not in B))
        closed=all(all(tuple(f(t) for t in zip(*aa)) in F for aa in itertools.product(F,repeat=3)) for F in fibers.values())
        assert closed==all(B&x for x in H)
res['general_ops']=320
assert o.lower_bounds([{0,1},{0,2},{0,3}])==(1,1)
assert DPLL(1,[[]]).solve() is False and siggers_search(2,[set()])['exists'] is True
# Qwen guarded family, counting free inactive variables exactly.
def nested(d):
    if d==0:return 3,[((0,1,2),(1,2,4))],[(0,1,2)]
    n,cs,leaves=nested(d-1);g=2*n;out=[]
    for vs,rr in cs:
        out.append(((g,)+vs,tuple(sorted({x<<1 for x in rr}|{(x<<1)|1 for x in range(1<<len(vs))}))))
        out.append(((g,)+tuple(v+n for v in vs),tuple(sorted({(x<<1)|1 for x in rr}|{x<<1 for x in range(1<<len(vs))}))))
    return 2*n+1,out,leaves+[tuple(v+n for v in a) for a in leaves]
rows=[]
for d in range(5):
    n,cs,ls=nested(d)
    for neg in (False,True):
        tabs=cs+([((v,),(0,)) for l in ls for v in l] if neg else [])
        st,c,w,info=m.solve(n,tabs,count=True,max_nodes=512,cut=0)
        assert c==(0 if neg else 3<<(4*((1<<d)-1)))
        rows.append(dict(d=d,n=n,sat=not neg,**info))
res['nested']=rows
# Fixed-budget random threshold cases. Independent DPLL (corrected) uses original CNF.
rows=[]
for n in (24,40,60):
    for trial in range(8):
        clauses=[];cs=[]
        for _ in range(round(4.267*n)):
            vs=tuple(rng.sample(range(n),3));bad=rng.randrange(8)
            clauses.append([-(v+1) if bad>>j&1 else v+1 for j,v in enumerate(vs)]);cs.append((vs,tuple(r for r in range(8) if r!=bad)))
        t=perf_counter();truth=DPLL(n,clauses).solve(node_cap=20000);base=perf_counter()-t
        st,c,w,info=m.solve(n,cs,max_nodes=32,depth=6,cut=1)
        if truth is not None and st!='unknown':assert (st=='sat')==truth
        rows.append(dict(n=n,trial=trial,oracle=truth,oracle_seconds=base,result=st,**info))
res['threshold']=rows
# Palomar control (not a universal lower bound). Explicit CNF to tables for small h.
rows=[]
for h in (3,4,5,6):
    n,cnf=php_cnf(h);cs=[]
    for cl in cnf:
        vs=tuple(abs(v)-1 for v in cl);bad=sum((v<0)<<j for j,v in enumerate(cl));cs.append((vs,tuple(r for r in range(1<<len(vs)) if r!=bad)))
    st,c,w,info=m.solve(n,cs,max_nodes=32,depth=6,cut=1);assert st!='sat';rows.append(dict(holes=h,n=n,result=st,**info))
res['pigeonhole']=rows
# V8 patched code, isolated imports
sys.path.insert(0,str(Path(__file__).parent/'v8_patch'/'decanta_v8'))
import hibrido
for q in (2,3,4):
    for b in range(q):
        a,w=hibrido.solve(1,q,[((0,),((b,),)*q)])[0];assert a==1 and w==(b,)
        a,w=hibrido.solve(1,q,[((0,),((b,),)*q),((0,),(((b+1)%q,),))])[0];assert a==0 and w is None
res['v8_patch_checks']=18
Path('adicionales.json').write_text(json.dumps(res,indent=2));print('general ops',res['general_ops'],'nested',len(res['nested']),'v8',res['v8_patch_checks']);print('random threshold',Counter(r['result'] for r in res['threshold']),'oracle complete',sum(r['oracle'] is not None for r in res['threshold']));print('pigeonhole',[(r['holes'],r['result']) for r in res['pigeonhole']])
