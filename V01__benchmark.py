"""Reproducible benchmark con familias NP-completas y control de falsación.
Semilla fija. Casos generados, no representativos de toda la clase de problemas.
"""
from decanta import *
from itertools import combinations,product
import random,statistics,json,sys,gc
from time import perf_counter
SEED=20261204
rng=random.Random(SEED)
def ms(fn):
    t=perf_counter();r=fn();return r,(perf_counter()-t)*1000

def sudoku():
    units=[tuple(r*4+c for c in range(4)) for r in range(4)]+[tuple(r*4+c for r in range(4)) for c in range(4)]+[tuple(4*r+c for r in range(b//2*2,b//2*2+2) for c in range(b%2*2,b%2*2+2)) for b in range(4)]
    pairs=sorted({tuple(sorted(p)) for u in units for p in combinations(u,2)})
    cs=[neq(i,j,4) for i,j in pairs]
    sols,_=reference(16,4,cs,limit=1000)
    assert len(sols)==288
    queries=[]
    for k in range(12):
        s=rng.choice(sols);positions=rng.sample(range(16),4+k%7)
        ex=[fixed(i,s[i],4) for i in positions]
        if k in (4,10):
            i=positions[0];ex.append(fixed(i,(s[i]+1)%4,4))
        queries.append(ex)
    return cs,queries

def sat_base(n):
    planted=[rng.randrange(2) for _ in range(n)]
    def make(plant):
        vs=tuple(sorted(rng.sample(range(n),3)))
        signs=tuple(rng.randrange(2) for _ in vs)
        if plant and not any(planted[v]==s for v,s in zip(vs,signs)):
            z=rng.randrange(3);signs=tuple(planted[v] if i==z else s for i,(v,s) in enumerate(zip(vs,signs)))
        return clause(vs,signs)
    base=list({make(True) for _ in range(2*n)})
    # deterministic order; hash consists only of integer tuples
    base.sort(key=lambda c:(c.vs,c.allowed))
    queries=[]
    for k in range(10):
        ex=[make(k%3!=0) for _ in range(2*n)]
        if k==9:ex.extend((fixed(0,0,2),fixed(0,1,2)))
        queries.append(ex)
    return base,queries

def color_base(n):
    p=[i%3 for i in range(n)];rng.shuffle(p)
    pairs=list(combinations(range(n),2));allowed=[(i,j) for i,j in pairs if p[i]!=p[j]]
    b=rng.sample(allowed,n);base=[neq(i,j,3) for i,j in b]
    queries=[]
    for k in range(10):
        pool=[a for a in (pairs if k%3==0 else allowed) if a not in b]
        ex=[neq(i,j,3) for i,j in rng.sample(pool,min(n,len(pool)))]
        if k==9:ex.extend(neq(i,j,3) for i,j in combinations(range(4),2))
        queries.append(ex)
    return base,queries

def cover_base(n):
    selected=set(rng.sample(range(n),n//3));others=set(range(n))-selected
    def make(plant):
        vs=tuple(sorted(rng.sample(sorted(selected),1)+rng.sample(sorted(others),2))) if plant else tuple(sorted(rng.sample(range(n),3)))
        return one(vs)
    base=sorted({make(True) for _ in range(n//2)},key=lambda c:c.vs)
    queries=[]
    for k in range(10):
        ex=[make(k%3!=0) for _ in range(n)]
        if k==9:ex.extend((fixed(0,0,2),fixed(0,1,2)))
        queries.append(ex)
    return base,queries

def sort_cs(cs,order):
    rank={v:i for i,v in enumerate(order)}
    return sorted(cs,key=lambda c:(max(rank[v] for v in c.vs),len(c.vs),tuple(sorted(rank[v] for v in c.vs))))
def compile_once(n,q,base,extra,order,cap=300000):
    start=perf_counter();m=MDD(n,q,order,cap=cap)
    try:
        r=m.compile(sort_cs(base,order));r=m.compile(sort_cs(extra,order),r)
        ans=m.witness(r);cnt=m.count(r);reachable=m.reachable(r)
        ans_ms=(perf_counter()-start)*1000
        return {'status':'ok','ms':ans_ms,'count':cnt,'witness':ans,'nodes':len(m.nodes),'live':reachable,'calls':m.calls}
    except Budget as e:return {'status':'budget','ms':(perf_counter()-start)*1000,'reason':str(e),'nodes':len(m.nodes),'calls':m.calls}

def group(name,n,q,base,queries):
    # Same ordering for cold/warm, calculated from fixed base only.
    order=graph_order(n,base);base=sort_cs(base,order)
    m=MDD(n,q,order)
    start=perf_counter()
    try:
        k=m.compile(base);base_ms=(perf_counter()-start)*1000;base_count=m.count(k);base_live=m.reachable(k);base_nodes=len(m.nodes)
    except Budget:
        k=None;base_ms=(perf_counter()-start)*1000;base_count=None;base_live=None;base_nodes=len(m.nodes)
    rows=[]
    for i,ex in enumerate(queries):
        ex=sort_cs(ex,order);all_cs=base+ex
        (ans,refnodes),refms=ms(lambda:reference(n,q,all_cs,limit=2))
        assert all(verify(x,all_cs,n,q) for x in ans)
        refcat=min(2,len(ans))
        cold=compile_once(n,q,base,ex,order)
        if k is not None:
            m.reset_budget();t=perf_counter();before=len(m.nodes)
            try:
                r=m.compile(ex,k);sol=m.witness(r);cnt=m.count(r);live=m.reachable(r)
                warm={'status':'ok','ms':(perf_counter()-t)*1000,'count':cnt,'witness':sol,'nodes':len(m.nodes),'new_nodes':len(m.nodes)-before,'live':live,'calls':m.calls,'cache_hits':m.cache_hits}
            except Budget as e:warm={'status':'budget','ms':(perf_counter()-t)*1000,'nodes':len(m.nodes),'reason':str(e),'calls':m.calls}
        else:warm={'status':'base_budget'}
        for x in (cold,warm):
            if x['status']=='ok':
                assert min(2,x['count'])==refcat,(name,n,i,x,refcat)
                assert (x['witness'] is None) if not x['count'] else verify(x['witness'],all_cs,n,q)
        if cold['status']==warm['status']=='ok':assert cold['count']==warm['count']
        board=ans[0] if ans else None
        t=perf_counter()
        for _ in range(100):
            if board is not None:assert verify(board,all_cs,n,q)
        verify_ms=(perf_counter()-t)*10 if board is not None else None
        rows.append({'id':i,'reference_category':refcat,'reference_ms':refms,'reference_nodes':refnodes,'verify_ms':verify_ms,
                     'constraints':len(all_cs),'cold':cold,'warm':warm})
        print(name,n,i,refcat,cold['status'],warm['status'],flush=True) if cold['status']!='ok' or warm['status']!='ok' else None
    def summary(kind):
        ok=[r[kind] for r in rows if r[kind]['status']=='ok']
        return {'ok':len(ok),'median_ms':statistics.median(x['ms'] for x in ok) if ok else None,
                'median_live':statistics.median(x['live'] for x in ok) if ok else None,'max_nodes':max(x.get('nodes',0) for x in (r[kind] for r in rows))}
    out={'family':name,'n':n,'q':q,'cases':len(rows),'valid':sum(r['reference_category']>0 for r in rows),
         'no_solution':sum(r['reference_category']==0 for r in rows),'unique':sum(r['reference_category']==1 for r in rows),
         'raw_assignments':q**n,'base_count':base_count,'base_ms':base_ms,'base_live':base_live,'base_nodes':base_nodes,
         'cold':summary('cold'),'warm':summary('warm'),
         'reference_ms':statistics.median(r['reference_ms'] for r in rows),
         'verify_ms':statistics.median(r['verify_ms'] for r in rows if r['verify_ms'] is not None),
         'rows':rows}
    print({k:v for k,v in out.items() if k!='rows'},flush=True)
    return out

def adversarial():
    rows=[]
    for k in (4,8,12,16,20):
        n=2*k;base=[eq(i,i+k,2) for i in range(k)]
        natural=tuple(range(n));guided=graph_order(n,base)
        a=compile_once(n,2,base,[],natural);b=compile_once(n,2,base,[],guided)
        assert b['count']==2**k
        if a['status']=='ok':assert a['count']==2**k
        row={'pairs':k,'n':n,'expected_solutions':2**k,'natural':a,'guided':b}
        rows.append(row);print('control',k,{x:row[x] for x in ('natural','guided')},flush=True)
    return rows

def oracle_test():
    count=0
    for i in range(100):
        n=rng.randint(1,7);q=rng.choice([2,3]);cs=[]
        for _ in range(rng.randint(0,8)):
            vs=tuple(rng.sample(range(n),rng.randint(1,min(3,n))))
            allowed=tuple(a for a in product(range(q),repeat=len(vs)) if rng.random()<0.5)
            cs.append(Constraint(vs,allowed))
        brute=sum(verify(a,cs,n,q) for a in product(range(q),repeat=n))
        for order in (tuple(range(n)),graph_order(n,cs)):
            m=MDD(n,q,order);root=m.compile(cs);assert m.count(root)==brute
            w=m.witness(root)
            assert (w is None) if not brute else verify(w,cs,n,q)
        count+=1
    return count

def run(out):
    report={'seed':SEED,'cap_nodes':300000,'cap_apply_calls':2000000,'oracle_cases':oracle_test(),'groups':[]}
    base,ex=sudoku();report['groups'].append(group('sudoku_4x4',16,4,base,ex))
    for name,fn,q,sizes in [('3-SAT',sat_base,2,(12,18,24)),('coloracion_3',color_base,3,(8,12,16)),('cobertura_exacta',cover_base,2,(12,18,24))]:
        for n in sizes:
            base,ex=fn(n);report['groups'].append(group(name,n,q,base,ex))
            with open(out,'w') as f:json.dump(report,f,indent=2)
            gc.collect()
    report['control_orden']=adversarial()
    with open(out,'w') as f:json.dump(report,f,indent=2)
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'resultados.json')
