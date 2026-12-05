import random,time,json
from itertools import combinations
from certificados import hall_certificate,verify
from dependencias import enrich,identities
from motor13 import solve,solve_cnf
from motor12 import quotient

def models(n,cs):
    return {w for w in range(1<<n) if all(sum((w>>v&1)<<i for i,v in enumerate(vs)) in rows for vs,rows in cs)}
def sat(n,cs):
    return any(all(any((w>>(abs(v)-1)&1)==(v>0) for v in c) for c in cs) for w in range(1<<n))
def php(m,n):
    groups=[[i*n+j+1 for i in range(m)] for j in range(n)]
    return [[i*n+j+1 for j in range(n)] for i in range(m)]+[[-a,-b] for g in groups for a,b in combinations(g,2)]
rng=random.Random(20261205); out={}; trials=2000; certified=0
for t in range(trials):
    n=rng.randrange(1,9);cs=[]
    for _ in range(rng.randrange(0,23)):
        vs=rng.sample(range(1,n+1),rng.randrange(0,min(4,n)+1));cs.append([v if rng.randrange(2) else -v for v in vs])
    p=hall_certificate(n,cs)
    if p is not None:
        assert verify(n,cs,p) and not sat(n,cs);certified+=1
out['random_cnf']={'trials':trials,'certified':certified,'wrong':0,'note':'includes empty clauses; coverage not representative'}
# Nondegenerate instances of disjoint demands and disjoint resources; no empty clauses.
# Ground truth here is complete matching feasibility, checked by Boolean brute force.
cts={'trials':500,'sat':0,'unsat':0,'certified':0,'wrong':0}
for t in range(cts['trials']):
    n=rng.randint(2,10); v=list(range(1,n+1)); rng.shuffle(v)
    ds=[[] for _ in range(rng.randint(1,n))]
    for x in v:ds[rng.randrange(len(ds))].append(x)
    ds=[g for g in ds if g]; rng.shuffle(v)
    gs=[[] for _ in range(rng.randint(1,n))]
    for x in v:gs[rng.randrange(len(gs))].append(x)
    clauses=ds+[[-u,-w] for g in gs for u,w in combinations(g,2)]
    truth=sat(n,clauses);p=hall_certificate(n,clauses)
    cts['sat' if truth else 'unsat']+=1
    if p is not None: assert verify(n,clauses,p) and not truth;cts['certified']+=1
    assert (p is None)==truth
out['disjoint_demands_resources']=cts
# Hall-deficient strict subset: demands {1,2}, {3,4}, {5,6}, {7,8,9};
# first three share two resources {1,3,5} and {2,4,6}; rest singleton.
cs=[[1,2],[3,4],[5,6],[7,8,9]]+[[-u,-v] for g in [(1,3,5),(2,4,6)] for u,v in combinations(g,2)]
p=hall_certificate(9,cs);assert p and verify(9,cs,p) and not sat(9,cs)
# Delete edge that supports a used AMO cut: verifier rejects even though y still sums.
assert not verify(9,[c if c!=[-1,-3] else [-1,3] for c in cs],p)
assert not verify(9,cs,[('amo',[1,1],1)])
assert not verify(9,cs,[('clause',0,-1)])
assert not verify(2,[[1],[2]],[('clause',0,1),('clause',1,1),('amo',[1,2],1)])
out['hall_subset']={'certificate':p,'tamper_tests':4}
sc=[]
for h in [2,3,4,5,6,8,16,32,64]:
    cs=php(h+1,h);start=time.perf_counter();p=hall_certificate(h*(h+1),cs);dt=time.perf_counter()-start
    start=time.perf_counter();assert p and verify(h*(h+1),cs,p);vt=time.perf_counter()-start
    sc.append({'holes':h,'clauses':len(cs),'terms':len(p),'bytes_json':len(json.dumps(p)),'recognize_s':dt,'verify_s':vt})
for h in [1,2,3,4,5,8]:assert hall_certificate(h*h,php(h,h)) is None
out['php']=sc
for t in range(1500):
    n=rng.randrange(0,8);cs=[]
    for _ in range(rng.randrange(0,12)):
        vs=tuple(rng.sample(range(n),rng.randrange(min(n,4)+1)));rows=tuple(r for r in range(1<<len(vs)) if rng.randrange(2));cs.append((vs,rows))
    assert models(n,cs)==models(n,enrich(n,cs))
    st,c,w,_=solve(n,cs,count=True,max_nodes=1024,depth=10); m=models(n,cs)
    assert st==('sat' if m else 'unsat') and c==len(m) and (w in m if m else w is None)
# z=x AND y, w=x AND y, rows 000 001 010 111, little endian.
cs=(((0,1,2),(0,1,2,7)),((0,1,3),(0,1,2,7)))
assert quotient(4,cs)[0]==4 and quotient(4,enrich(4,cs))[0]==3
out['functional']={'trials':1500,'discrepancies':0,'and_original':4,'and_after':3}
for h in [5,6,12]:
    st,c,w,info=solve_cnf(h*(h+1),php(h+1,h),max_nodes=1,depth=0);assert st=='unsat' and info['route']=='hall_farkas'
out['adapter_php']=[5,6,12]
print(json.dumps(out,indent=2));print('PASS')
