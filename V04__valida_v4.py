"""Independent exhaustive checks on new recognition and decision backends."""
from universal import *
import planner as p
import ctypes as C
from decanta import *
from itertools import product,permutations,combinations
from random import Random
from collections import Counter
import json
R=Random(8842);K=Knowledge();checked=Counter()
def exhaustive(n,q,cs):
    return int(any(verify(a,cs,n,q) for a in product(range(q),repeat=n)))
def test(n,q,cs,expected=None):
    e=exhaustive(n,q,cs) if expected is None else expected
    plan=p.compile_plan(n,q,cs,1);v=plan.solve(3)
    assert v['status']!='budget' and v['count']==e,(n,q,cs,e,v)
    if e:assert verify(v['witness'],cs,n,q)
    checked[plan.kind]+=1
for i in range(350):
    n=R.randrange(1,10);cs=[]
    for j in range(R.randrange(1,45)):
        vs=tuple(R.sample(range(n),R.randint(1,min(4,n))))
        s=tuple(R.randrange(2) for _ in vs)
        cs.append(Clause(vs,s))
    test(n,2,cs)
# Force exact CDCL even on small Boolean cases and compare exhaustive truth.
for i in range(250):
    n=R.randrange(3,9);cls=[];cs=[]
    for j in range(R.randrange(4,45)):
        vs=tuple(R.sample(range(n),3));s=tuple(R.randrange(2) for _ in vs);c=Clause(vs,s)
        cls.append(tuple((v+1)*(2*a-1) for v,a in zip(vs,s)));cs.append(c)
    e=exhaustive(n,2,cs);off,lit=p.pack(cls);a=(p.I*n)();st=(C.c_longlong*4)()
    v=p.SAT(n,len(cls),off,lit,3000,a,st)
    assert v==(1 if e else -1)
    if v==1:assert verify(list(a),cs,n,2)
    checked['direct CDCL']+=1
for i in range(120):
    n=R.randrange(2,9);cs=[]
    for j in range(R.randrange(1,15)):
        vs=tuple(R.sample(range(n),R.randrange(1,n+1)));b=R.randrange(2)
        cs.append(rule(vs,2,lambda a,b=b:sum(a)%2==b))
    test(n,2,cs)
    # Same constraints represented as CNF; recover joint affine semantics.
    cls=[Clause(c.vs,tuple(1-x for x in a)) for c in cs for a in product(range(2),repeat=len(c.vs)) if a not in c.allowed]
    test(n,2,cls)
for i in range(100):
    n=R.randrange(2,9);cs=[]
    for j in range(R.randrange(1,10)):
        vs=tuple(R.sample(range(n),R.randrange(1,n+1)));c=run_signature(R.randrange(2) for _ in vs)
        cs.append(RunConstraint(vs,c))
    test(n,2,cs)
# Test independent resource groups via exhaustive enumeration, including
# infeasible Hall deficits not obvious from total resource count.
for i in range(80):
    g=R.randrange(1,5);h=R.randrange(1,5);slots=[[] for _ in range(h)];cs=[];n=0
    for j in range(g):
        r=R.sample(range(h),R.randrange(1,h+1));vs=tuple(range(n,n+len(r)));n+=len(r)
        cs.append(Clause(vs,(1,)*len(vs)))
        for v,k in zip(vs,r):slots[k].append(v)
        for a,b in combinations(vs,2):cs.append(Clause((a,b),(0,0)))
    for vs in slots:
        for a,b in combinations(vs,2):cs.append(Clause((a,b),(0,0)))
    e=exhaustive(n,2,cs) if n<=13 else int(any(all(k in [j for j,v in enumerate(slots) if any(x in v for x in cs0.vs)] for k,cs0 in zip(p,[c for c in cs if all(c.signs)])) for p in permutations(range(h),g)))
    test(n,2,cs,e)
for i in range(60):
    n=R.randrange(3,9);ed={(a,b) for a,b in combinations(range(n),2) if R.random()<.48};ed|={(b,a) for a,b in ed}
    allowed=tuple((a,b) for a,b in product(range(n),repeat=2) if a!=b);er=tuple(sorted(ed))
    cs=[Constraint((a,b),allowed) for a,b in combinations(range(n),2)]+[Constraint((a,a+1),er) for a in range(n-1)]
    e=int(any(all((a,b) in ed for a,b in zip(p,p[1:])) for p in permutations(range(n))))
    test(n,n,cs,e)
for i in range(120):
    n=R.randrange(1,13);w=[R.randrange(1,100) for _ in range(n)];t=R.randrange(sum(w)+1)
    e=any(sum(x*y for x,y in zip(a,w))==t for a in product(range(2),repeat=n))
    a=(p.I*n)();st=(C.c_longlong*4)();v=p.SUB(n,p.arr(w,p.U),t,3000,a,st)
    assert v==(1 if e else -1)
    if v==1:assert sum(x*y for x,y in zip(a,w))==t
    checked['subset independent brute']+=1
print('validation',sum(checked.values()),dict(checked),flush=True)
json.dump(dict(checked=checked,total=sum(checked.values())),open(ROOT/'validacion_v4.json','w'),indent=2)
