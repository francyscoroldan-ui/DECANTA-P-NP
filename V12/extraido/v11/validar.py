from estructura import *
import json,random
from pathlib import Path
R=random.Random(20261205);HERE=Path(__file__).parent;out={}
def save():
    (HERE/'resultados_validacion.json').write_text(json.dumps(out,indent=2))
def refclass(k,rr):
    # Independent tests: complete implicational representation, pair projections,
    # affine generation from differences. No op_values/defects.
    S=set(rr);U=range(1<<k);M=(1<<k)-1;a=set()
    for dual,op in ((False,'meet'),(True,'join')):
        Q={r^M if dual else r for r in S};ok=True
        for f in U:
            if f in Q:continue
            hit=[r for r in Q if r&f==f]
            z=M
            for r in hit:z&=r
            if hit and z==f:ok=False;break
        if ok:a.add(op)
    if not S:a.update(('majority','xor'))
    else:
        masks=[1<<i for i in range(k)]+[(1<<i)|(1<<j) for i,j in combinations(range(k),2)]
        projections=[{r&m for r in S} for m in masks]
        if all(f in S or any(f&m not in p for m,p in zip(masks,projections)) for f in U):a.add('majority')
        o=rr[0];span={0}
        for x in S:span|={y^o^x for y in span}
        if {x^o for x in span}==S:a.add('xor')
    if 0 in S:a.add('zero')
    if M in S:a.add('one')
    return a
hist=Counter()
for k in (1,2,3,4):
    for z in range(1<<(1<<k)):
        rr=tuple(i for i in range(1<<k) if z>>i&1)
        a=classify(k,rr);assert a==refclass(k,rr),(k,rr,a,refclass(k,rr))
        if k==4:hist[','.join(sorted(a))]+=1
    print('relations',k,1<<(1<<k),flush=True)
out['classification']={'total':4+16+256+65536,'arity4_profiles':dict(hist)};save()
# All 256 ternary relations, all operations and cuts, independently condition every fiber.
checks=0;mins=0
for z in range(256):
    rr=tuple(i for i in range(8) if z>>i&1);cs=(((0,1,2),rr),)
    for op in OPS:
        E=hypergraph(cs,op);feas=[]
        for B in range(8):
            vs=tuple(bitids(B))
            holds=all(all(op in refclass(len(v),r) for v,r in restrict(cs,{v:bits>>i&1 for i,v in enumerate(vs)})) for bits in range(1<<len(vs)))
            assert holds==all(e&B for e in E)
            if holds:feas.append(B.bit_count())
            checks+=1
        k=min(feas);a=hitting(E,k);assert a is not None and a.bit_count()==k
        if k:assert hitting(E,k-1) is None
        mins+=1
out['backdoor_theorem']={'fiber_checks':checks,'minimum_cuts':mins};save();print('backdoor',checks,mins,flush=True)
# Random small CSPs; compare each applicable kernel and portfolio against independent brute force.
lib={op:[] for op in OPS}
for z in range(1,256):
    rr=tuple(i for i in range(8) if z>>i&1)
    for op in classify(3,rr)&set(OPS):lib[op].append(rr)
stats=Counter();routes=Counter()
for j in range(1800):
    n=R.randrange(3,10);cs=[];kind=OPS[j%len(OPS)] if j<1000 else None
    for _ in range(R.randrange(1,13)):
        if kind:
            rr=R.choice(lib[kind]);k=3
        else:
            k=R.randrange(1,min(4,n)+1);rr=tuple(i for i in range(1<<k) if R.random()<.5)
        cs.append((tuple(R.sample(range(n),k)),rr))
    if j%3==0:
        for _ in range(R.randrange(1,4)):cs.append(((R.randrange(n),),(R.randrange(2),)))
    cs=normalize(n,cs)
    valid=[w for w in range(1<<n) if verify(n,cs,w)]
    for op in common(cs):
        w=dispatch(n,cs,op);assert (w is not None)==bool(valid) and (w is None or w in valid),(op,cs,w,valid)
        stats[op]+=1
    s,w,st=solve(n,cs,k=2,adaptive=2);routes[st['route']]+=1;stats[s]+=1
    if s=='sat':assert w in valid
    if s=='unsat':assert not valid
    if j%300==299:print('instances',j+1,dict(stats),flush=True)
out['random_csp']={'instances':1800,'kernel_checks':dict(stats),'routes':dict(routes)};save()
