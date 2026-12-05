import json,random,itertools,collections
from time import perf_counter
from pathlib import Path
import motor12 as m,occ,modular
from v11 import estructura as e, energia as en
rng=random.Random(20261205); result={};root=Path(__file__).parent

def oracle(n,cs):
    return [w for w in range(1<<n) if all(sum((w>>v&1)<<j for j,v in enumerate(vs)) in rr for vs,rr in cs)]
def checks():
    totals=collections.Counter();routes=collections.Counter()
    for i in range(2400):
        n=rng.randint(0,9);cs=[]
        for _ in range(rng.randint(0,12)):
            k=rng.randint(0,min(n,4));vs=tuple(rng.sample(range(n),k));rr=tuple(r for r in range(1<<k) if rng.random()<.6)
            if rr and rng.random()<.3:rr+=rr[:2]
            cs.append((vs,rr))
        sols=oracle(n,cs);nn,sub,mp,p=m.quotient(n,e.normalize(n,cs));res=[] if nn is None else sorted(m.lift(w,mp) for w in oracle(nn,sub));assert res==sols
        totals['quotient']+=1
        for count in (False,True):
            st,c,w,info=m.solve(n,cs,count=count,max_nodes=512);totals['count' if count else 'decision']+=1
            if st=='unknown':totals['unknown']+=1;continue
            assert (st=='sat')==bool(sols) and (w in sols if sols else w is None)
            if count:assert c==len(sols)
            routes.update(info['routes']);totals['sat' if st=='sat' else 'unsat']+=1
    result['small']={**totals,'routes':routes};print('small',dict(totals),dict(routes),flush=True)
    cases=[(3,[((0,1,2),tuple(r for r in range(8) if mask>>r&1))]) for mask in range(256)]
    for _ in range(400):cases.append((5,[(tuple(rng.sample(range(5),3)),tuple(r for r in range(8) if rng.random()<.7)) for _ in range(4)]))
    for n,cs in cases:
        def ok(s):
            for vs,rr in cs:
                t=sum((s>>v&1)<<j for j,v in enumerate(vs));rs={r^t for r in rr}
                if any(a&b not in rs for a in rs for b in rs):return False
            return True
        recognized=any(ok(s) for s in range(1<<n));st,w=m.renamed_horn(n,cs);assert (st!='unknown')==recognized
        if recognized:assert (st=='sat')==bool(oracle(n,cs))
    result['rename_checks']=len(cases);print('rename',len(cases),flush=True)
    def balanced(n,ed,B):return any(all(((w>>u&1)^(w>>v&1))==s for u,v,s in ed if u not in B and v not in B) for w in range(1<<n))
    edges=[(0,1,1),(0,2,1),(1,2,1),(0,3,1),(0,4,1),(3,4,1)]
    B,_=occ.signed_cut(5,edges,1);assert B=={0}
    for i in range(260):
        n=rng.randint(1,8);ed=[(u,v,rng.randrange(2)) for u,v in itertools.combinations(range(n),2) if rng.random()<.45];k=rng.randrange(3)
        expected=any(balanced(n,ed,set(B)) for j in range(k+1) for B in itertools.combinations(range(n),j));B,stats=occ.signed_cut(n,ed,k)
        assert (B is not None)==expected
        if B is not None:assert len(B)<=k and balanced(n,ed,B)
    result['OCT_checks']=261;print('OCT',261,flush=True)
    hits=0
    for _ in range(250):
        n=rng.randint(1,8);u=[tuple(rng.randint(-5,5) for _ in range(2)) for i in range(n)];p=[(a,b,tuple(rng.randint(-5,5) for _ in range(4))) for a,b in itertools.combinations(range(n),2) if rng.random()<.4]
        z,w,info=occ.solve_energy(u,p,2)
        if z is not None:assert z==min(en.eval_energy(u,p,x) for x in itertools.product((0,1),repeat=n));hits+=1
    result['energy']={'decided':hits,'unknown':250-hits};print('energy',result['energy'],flush=True)
    for i in range(350):
        q=rng.choice([2,3,4,6,8,9,12]);n=rng.randrange(1,5);r=rng.randrange(1,4);H=[[rng.randrange(q) for _ in range(n)] for j in range(r)];b=[rng.randrange(q) for j in range(r)]
        if i%2==0:
            x=[rng.randrange(q) for j in range(n)];b=[sum(a*t for a,t in zip(row,x))%q for row in H]
        cut=rng.randrange(n+1);sol=[x for x in itertools.product(range(q),repeat=n) if all(sum(a*t for a,t in zip(row,x))%q==c for row,c in zip(H,b))];langs=collections.defaultdict(set)
        for x in sol:langs[x[:cut]].add(x[cut:])
        a=modular.analyze(H,b,q,cut);assert a==dict(compatible=bool(sol),count=len(sol),width=len({frozenset(l) for l in langs.values()}))
    result['modular_checks']=350;print('modular',350,flush=True)

def eo(k,edges,pins=()):return [((3*i,3*i+1,3*i+2),(1,2,4)) for i in range(k)]+[((3*u,3*v),(0,3)) for u,v in edges]+[((v,),(b,)) for v,b in pins]
def scale():
    rows=[]
    for k in (8,32,128,512,2048,8192):
        edges={(i,(i+1)%k) for i in range(k)}|{(i,(i+k//2)%k) for i in range(k)}
        for neg in (False,True):
            cs=eo(k,sorted(edges),[(0,1),(3*(k-1),0)] if neg else [])
            st,c,w,info=m.solve(3*k,cs,count=True,max_nodes=512,cut=0)
            assert c==(0 if neg else (1<<k)+1)
            rows.append(dict(family='EO cyclic equalities',n=3*k,sat=not neg,**info));print('EO',k,neg,st,round(info['seconds'],4),dict(info['routes']),flush=True)
    for n in (64,256,1024):
        cs=[((i,(i+1)%n),(1,2)) for i in range(n)]
        for neg in (False,True):
            rr=list(cs)
            if neg:rr[-1]=(rr[-1][0],(0,3))
            st,c,w,info=m.solve(n,rr,count=True);assert c==(0 if neg else 2)
            rows.append(dict(family='parity ring',n=n,sat=not neg,**info))
    for n in (10,14,18):
        stat=collections.Counter();t=perf_counter()
        for j in range(12):
            cs=[(tuple(rng.sample(range(n),3)),tuple(x for x in range(8) if x!=bad)) for bad in [rng.randrange(8) for _ in range(round(4.267*n))]]
            def exists(i,w):
                for vs,rr in cs:
                    if max(vs)<i and sum((w>>v&1)<<j for j,v in enumerate(vs)) not in rr:return False
                return True if i==n else exists(i+1,w) or exists(i+1,w|(1<<i))
            truth=exists(0,0);st,c,w,info=m.solve(n,cs,max_nodes=64,depth=8,cut=1);stat[st]+=1
            if st!='unknown':assert (st=='sat')==truth
        rows.append(dict(family='random 3SAT threshold',n=n,**stat,seconds_including_oracle=perf_counter()-t));print('3SAT',n,dict(stat),flush=True)
    result['scale']=rows
if __name__=='__main__':
    checks();scale();(root/'resultados12.json').write_text(json.dumps(result,indent=2))
