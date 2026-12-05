from estructura import *
from energia import solve as energy_solve, eval_energy, transform, delta, merge
from random import Random
from pathlib import Path
from itertools import product
import json
R=Random(123);HERE=Path(__file__).parent;rows=[]
def save():
    (HERE/'resultados_escala.json').write_text(json.dumps(rows,indent=2))
def test(f,n,cs,expected,k=4,adaptive=1):
    st,w,stat=solve(n,cs,k,adaptive);assert st==expected,(f,n,st,expected,stat)
    if st=='sat':assert verify(n,cs,w)
    r=dict(family=f,n=n,eqs=len(cs),answer=st,**stat);rows.append(r);save()
    print(f,n,st,stat['route'],round(stat['seconds'],4),flush=True)
# Old adversarial family: graph CNF on hypercube. New decision route avoids counting.
for d in (4,6,8,10,12):
    n=1<<d;cs=[((u,u^(1<<j)),(1,2,3)) for u in range(n) for j in range(d) if not u>>j&1]
    test('cube_sat',n,cs+[((0,),(0,))],'sat')
    test('cube_unsat',n,cs+[((0,),(0,)),((1,),(0,))],'unsat')
# Horn chain with mixed pins: constructive least model, negative proof by monotone closure.
Rhorn=tuple(i for i in range(8) if i!=3)  # x0&x1 -> x2
for n in (128,1024,8192,32768):
    cs=[((i,i+1,i+2),Rhorn) for i in range(n-2)]+[((0,),(1,)),((1,),(1,))]
    test('horn_chain_sat',n,cs,'sat')
    test('horn_chain_unsat',n,cs+[((n-1,),(0,))],'unsat')
# XOR chain; independent recurrence determines unique extension.
for n in (128,1024,8192):
    cs=[((i,i+1,i+2),(0,3,5,6)) for i in range(n-2)]+[((0,),(1,)),((1,),(0,))]
    want=[1,0]
    for i in range(2,n):want.append(want[-1]^want[-2])
    test('xor_chain_sat',n,cs+[((n-1,),(want[-1],))],'sat')
    test('xor_chain_unsat',n,cs+[((n-1,),(1^want[-1],))],'unsat')
# Shared guard: g=0 -> no triple all-1 (meet); g=1 -> even parity (xor).
# Disjoint groups sharing guard; one pin per triple to eliminate constant all-zero model.
r0=tuple(range(7));r1=(0,3,5,6);rr=tuple(sorted(tuple(x<<1 for x in r0)+tuple(1|(x<<1) for x in r1)))
for blocks in (8,32,128,512,1024):
    n=1+3*blocks;cs=[]
    for i in range(blocks):
        x=1+3*i;cs.extend([((0,x,x+1,x+2),rr),((x,),(1,))])
    # Two fibers have different common structural ops, no fixed-op cut <= 4.
    assert best_cut(cs,4) is None
    sub0=restrict(cs,{0:0});sub1=restrict(cs,{0:1})
    assert common(sub0)&set(OPS)=={'meet'} and common(sub1)&set(OPS)=={'xor'}
    test('heterogeneous_sat',n,cs,'sat')
    test('heterogeneous_unsat',n,cs+[((2,),(1,)),((3,),(1,))],'unsat')
# Independent small random energy tests; arbitrary signs; only exact if recognized.
pr=Counter();unknown=0
for j in range(800):
    n=R.randrange(2,9);un=tuple((R.randrange(-4,5),R.randrange(-4,5)) for _ in range(n));ps=[]
    sw=tuple(R.randrange(2) for _ in range(n))
    for u,v in combinations(range(n),2):
        if R.random()<.35:
            a=[R.randrange(-3,6) for _ in range(4)]
            if j<400:
                a[2]=max(a[2],a[0]+a[3]-a[1]);a=tuple(a[2*(x^sw[u])+(y^sw[v])] for x,y in product((0,1),repeat=2))
            ps.append((u,v,tuple(a)))
    val,w,st=energy_solve(un,ps,k=2)
    expected=min(eval_energy(un,ps,w) for w in product((0,1),repeat=n))
    if val is None:unknown+=1
    else:assert val==expected and eval_energy(un,ps,w)==expected;pr[st['cut_size']]+=1
    if j<400:assert val is not None and st['cut_size']==0
rows.append(dict(family='random_energy',instances=800,optimal=sum(pr.values()),unknown=unknown,cuts=dict(pr)));save();print('energy tests',pr,unknown,flush=True)
# Dense grids with mixed sign but hidden switching structure; certifies optimum by flow=cut.
for side in (8,16,32,64):
    n=side*side;sw=tuple(R.randrange(2) for _ in range(n));un=tuple((R.randrange(20),R.randrange(20)) for _ in range(n));ps=[]
    for u in range(n):
        for v in ((u+1,) if u%side<side-1 else ())+((u+side,) if u//side<side-1 else ()):
            a=(0,R.randrange(1,20),R.randrange(1,20),0)
            a=tuple(a[2*(x^sw[u])+(y^sw[v])] for x,y in product((0,1),repeat=2));ps.append((u,v,a))
    val,w,st=energy_solve(un,ps,k=0);assert val is not None and st['cut_size']==0
    rows.append(dict(family='switched_grid',n=n,pairs=len(ps),optimum=val,**st));save();print('energy grid',n,val,round(st['seconds'],4),flush=True)
# A frustrated hub atop the grid; flipping cannot make it globally submodular.
# Removing hub 0 repairs signs; every branch exactly optimizes by flow.
for n in (33,129,513,2049):
    un=tuple((R.randrange(10),R.randrange(10)) for _ in range(n));ps=[(i,i+1,(0,4,4,0)) for i in range(1,n-1)]
    for i in range(1,n):ps.append((0,i,(0,4,4,0) if i%2 else (4,0,0,4)))
    v,w,st=energy_solve(un,ps,k=1);assert v is not None and st['cut_size']==1 and st['branches']==2
    rows.append(dict(family='frustrated_hub',n=n,pairs=len(ps),optimum=v,**st));save();print('energy hub',n,v,round(st['seconds'],4),flush=True)
