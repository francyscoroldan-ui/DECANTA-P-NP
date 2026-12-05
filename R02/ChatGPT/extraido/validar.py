from permutaciones import *
import random,json,time,resource
from pathlib import Path
rng=random.Random(2026120502);results={'seed':2026120502};stat=Counter()
def oracle(n,q,cs):return {a for a in product(range(q),repeat=n) if verify(a,cs)}
for t in range(1000):
    n=rng.randrange(7);q=rng.choice((2,3,4));cs=[]
    for j in range(rng.randrange(9)):
        k=rng.randrange(min(n,3)+1);vs=tuple(rng.sample(range(n),k));prob=rng.choice((.2,.5,.9));rr=[r for r in product(range(q),repeat=k) if rng.random()<prob]
        if rr and rng.random()<.3:rr+=rr[:2]
        cs.append((vs,rr))
    if n>=2:
        for j in range(rng.randrange(n+1)):
            u,v=rng.sample(range(n),2);p=rng.sample(range(q),q);cs.append(((u,v),[(a,p[a]) for a in range(q) if rng.random()<.8]))
    truth=oracle(n,q,cs);nn,sub,ids,maps,s=quotient(n,q,cs);actual=set() if nn is None else {lift(w,ids,maps) for w in oracle(nn,q,sub)}
    assert actual==truth
    c,w,s=solve(n,q,cs);assert c==len(truth) and (w in truth if truth else w is None)
    stat['sat' if truth else 'unsat']+=1;stat['compressed']+=nn is not None and nn<n
results['random']=dict(stat);print(stat,flush=True)
for q in (3,4,5,8):
    for p,expected in ((tuple(range(q)),q),((1,0)+tuple(range(2,q)),q-2),(tuple((a+1)%q for a in range(q)),0)):
        c,w,s=solve(2,q,[((0,1),list(enumerate(range(q)))),((0,1),list(enumerate(p)))]);assert c==expected
results['cycles']=12
cs=[((u,v),[(a,b) for a,b in product(range(3),repeat=2) if a!=b]) for u,v in combinations(range(12),2)]
assert solve(12,3,cs,64)[0] is None;results['adverse']='K12 3-color known UNSAT, returns UNKNOWN at cap64'
scale=[]
for m in (32,128,512,2048,8192):
    q=3;ps=[tuple(rng.sample(range(q),q)) for _ in range(m)];cs=[]
    for i in range(m):
        cs.append(((3*i,3*i+1,3*i+2),[(z,x,y) for z,x,y in product(range(q),repeat=3) if (x+y)%q==z]))
        if i:
            inv=inverse(ps[i-1]);p=tuple(ps[i][inv[a]] for a in range(q));cs.append(((3*(i-1),3*i),list(enumerate(p))))
    inv=inverse(ps[0]);base=tuple(ps[-1][inv[a]] for a in range(q))
    for kind,perm,factor in [('free',(0,1,2),3),('fixed',(1,0,2),1),('unsat',(1,2,0),0)]:
        cases=cs+[((0,3*(m-1)),[(a,base[perm[a]]) for a in range(q)])]
        t=time.perf_counter();c,w,s=solve(3*m,q,cases,128);dt=time.perf_counter()-t;assert c==factor*q**m
        row=dict(m=m,n=3*m,kind=kind,count_bits=c.bit_length(),seconds=dt,**s);scale.append(row);print(row,flush=True)
results['scale']=scale;results['rss_peak_kib_process']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
Path(__file__).with_name('resultados.json').write_text(json.dumps(results,indent=2));print('PASS')
