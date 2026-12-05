"""Categorías simbólicas compartidas: no enumerar las soluciones del modelo base."""
from decanta import *
import generador_v1 as old
from pathlib import Path
from statistics import median
from random import Random
from time import perf_counter_ns,process_time_ns
from sys import getsizeof
from itertools import combinations,product
import json,math,sys
ROOT=Path(__file__).parent
R=Random(20261205)
def mem(x,seen=None):
    seen=set() if seen is None else seen
    if id(x) in seen:return 0
    seen.add(id(x));a=getsizeof(x)
    if isinstance(x,(list,tuple)):a+=sum(mem(y,seen) for y in x)
    elif isinstance(x,dict):a+=sum(mem(k,seen)+mem(v,seen) for k,v in x.items())
    return a
def now():return perf_counter_ns()
def elapsed(t):return (now()-t)/1000
def bench(fn,rep=10):
    out=[];cpu=[]
    for _ in range(3):
        t=now();c=process_time_ns()
        for j in range(rep):y=fn()
        out.append(elapsed(t)/rep);cpu.append((process_time_ns()-c)/1000/rep)
    return median(out),median(cpu),y
def compact(m,root):
    # Only reachable symbolic nodes; no construction history or complete answers.
    nodes=[(m.n,()),(m.n,())];mapping={0:0,1:1}
    def walk(i):
        if i not in mapping:
            k,ch=m.nodes[i];out=tuple(walk(c) for c in ch);mapping[i]=len(nodes);nodes.append((k,out))
        return mapping[i]
    r=walk(root)
    return tuple(nodes),r
class Categories:
    def __init__(self,n,q,base,order=None,cap=300000):
        self.n=n;self.q=q;self.order=tuple(order or graph_order(n,base));self.cap=cap
        m=MDD(n,q,self.order,cap=cap,apply_cap=2000000)
        root=m.compile(old.sort_cs(base,self.order))
        self.count=m.count(root);self.nodes,self.root=compact(m,root)
        self.bytes=mem((self.nodes,self.order,self.root))
        self.unique={x:i for i,x in enumerate(self.nodes) if i>1}
    def query(self,extra,exact=False):
        # Build only a transient overlay of query-specific nodes. Base DAG
        # is immutable, no answer/earlier-query result is cached.
        m=MDD(self.n,self.q,self.order,cap=self.cap,apply_cap=2000000)
        m.nodes=list(self.nodes);m.unique=self.unique.copy()
        root=m.compile(old.sort_cs(extra,self.order),self.root)
        count=m.count(root) if exact else int(root!=0)
        return count,m.witness(root),m.reachable(root) if exact else None
def case_group(family,n,q,base,queries,refs=None,order=None):
    t=now();row=dict(family=family,n=n,q=q,queries=[],base_rules=len(base),raw_assignments=q**n)
    try:ind=Categories(n,q,base,order=order)
    except Budget as e:return dict(row,prepare_us=elapsed(t),status='budget',reason=str(e))
    row.update(status='ok',prepare_us=elapsed(t),base_solutions=ind.count,nodes=len(ind.nodes),bytes=ind.bytes,index_total_bytes=mem((ind.nodes,ind.order,ind.unique,ind.root)),flat_payload_bytes=n*ind.count)
    for j,ex in enumerate(queries):
        if refs is None:
            try: ref,_=reference(n,q,base+ex,limit=2,cap=250000);expected=len(ref)
            except Budget:expected=None
        else:expected=refs[j]['reference_category']
        t=now()
        try:
            c,w,live=ind.query(ex,True);dt=elapsed(t)
            assert expected is None or min(c,2)==expected,(family,n,j,c,expected)
            if refs is not None and refs[j]['cold'].get('count') is not None:assert c==refs[j]['cold']['count']
            if c:assert verify(w,base+ex,n,q)
            # decision and witness only, fresh overlay each repeat
            d,dcpu,(found,a,_)=bench(lambda:ind.query(ex,False),rep=3 if dt>1000 else 20)
            assert found==int(bool(c)) and (not found or verify(a,base+ex,n,q))
            r=dict(id=j,status='ok',count=c,expected=expected,count_us=dt,query_us=d,cpu_us=dcpu,live_nodes=live,new_rules=len(ex),witness_verified=bool(c))
            if c:
                v,vc,_=bench(lambda:verify(a,base+ex,n,q),rep=100)
                r.update(verify_us=v,verify_cpu_us=vc,ratio=d/v)
        except Budget as e:r=dict(id=j,status='budget',elapsed_us=elapsed(t),reason=str(e),expected=expected)
        row['queries'].append(r)
    return row
def old_groups():
    old.rng.seed(old.SEED);assert old.oracle_test()==100
    groups=[('sudoku_4x4',16,4,*old.sudoku())]
    for name,fn,q,sizes in [('3-SAT',old.sat_base,2,(12,18,24)),('coloracion_3',old.color_base,3,(8,12,16)),('cobertura_exacta',old.cover_base,2,(12,18,24))]:
        for n in sizes:groups.append((name,n,q,*fn(n)))
    refs=json.load(open(ROOT/'resultados_v1.json'))['groups']
    for (f,n,q,b,e),g in zip(groups,refs):yield f,n,q,b,e,g['rows'],None
def pin_queries(w,q,k=10):
    n=len(w);out=[]
    for i in range(k):
        ids=R.sample(range(n),max(1, min(n,2+i%5)));ex=[fixed(v,w[v],q) for v in ids]
        if i%4==3:ex.append(fixed(ids[0],(w[ids[0]]+1)%q,q))
        out.append(ex)
    return out
def latin(k):
    n=k*k;u=[list(range(i*k,(i+1)*k)) for i in range(k)]+[list(range(i,n,k)) for i in range(k)]
    b=[neq(i,j,k) for v in u for i,j in combinations(v,2)]
    w=[(i+j)%k for i in range(k) for j in range(k)]
    return 'cuadrado_latino',n,k,b,pin_queries(w,k),None,None
def runs(a):
    return tuple(len(list(g)) for b,g in __import__('itertools').groupby(a) if b)
def nonogram(k):
    n=k*k;w=[R.randrange(2) for i in range(n)];rows=[tuple(range(i*k,(i+1)*k)) for i in range(k)];cols=[tuple(range(i,n,k)) for i in range(k)]
    b=[rule(v,2,lambda a,c=runs([w[i] for i in v]):runs(a)==c) for v in rows]
    qs=[]
    for i in range(10):
        x=[z for c in b for z in R.choice(c.allowed)]
        ex=[rule(v,2,lambda a,c=runs([x[j] for j in v]):runs(a)==c) for v in cols]
        if i%4==3:ex.extend([fixed(0,0,2),fixed(0,1,2)])
        qs.append(ex)
    return 'nonograma',n,2,b,qs,None,tuple(range(n))
def hamilton(k):
    v=list(range(k));es={tuple(sorted(e)) for e in combinations(v,2) if R.random()<.35}|{(i,i+1) for i in range(k-1)}
    allowed=tuple(sorted((i,j) for i,j in product(v,repeat=2) if tuple(sorted((i,j))) in es))
    b=[neq(i,j,k) for i,j in combinations(v,2)]+[Constraint((i,i+1),allowed) for i in range(k-1)]
    qs=[]
    for i in range(10):
        a,bv=R.sample(v,2)
        ex=[fixed(0,a,k),fixed(k-1,bv,k)]
        if i%4==3:ex.append(fixed(0,bv,k))
        qs.append(ex)
    return 'camino_hamiltoniano',k,k,b,qs,None,None
def match(k):
    b=[neq(i,j,k) for i,j in combinations(range(k),2)]
    for i in range(k):
        allowed=set(R.sample(range(k),min(k,3)))|{i};b.append(Constraint((i,),tuple((j,) for j in sorted(allowed))))
    return 'asignaciones_matching',k,k,b,pin_queries(list(range(k)),k),None,None
def parity(k):
    n=k*3;b=[];w=[R.randrange(2) for _ in range(n)]
    for i in range(k):
        v=(i*3,i*3+1,i*3+2);c=sum(w[j] for j in v)%2;b.append(rule(v,2,lambda a,c=c:sum(a)%2==c))
    return 'paridad',n,2,b,pin_queries(w,2),None,tuple(range(n))
def triangle(k):
    n=k*3;b=[neq(i,j,3) for x in range(k) for i,j in combinations(range(3*x,3*x+3),2)]
    return 'control_componentes',n,3,b,pin_queries([i%3 for i in range(n)],3),None,tuple(range(n))
def subsets(n):
    # Knowledge: suffix categories with exactly attainable sums, represented
    # by bitsets. No subset assignments catalogued. A query follows categories
    # by checking whether the remaining sum is attainable.
    ws=[R.randrange(1,100) for i in range(n)];t=now();a=[0]*(n+1);a[-1]=1
    for i in range(n-1,-1,-1):a[i]=a[i+1]|(a[i+1]<<ws[i])
    pre=elapsed(t);size=mem((ws,a))
    def solve(target):
        if target<0 or target>sum(ws) or not ((a[0]>>target)&1):return None
        w=[]
        for i,x in enumerate(ws):
            if (a[i+1]>>target)&1:w.append(0)
            else:w.append(1);target-=x
        assert target==0;return w
    # independent DP set oracle
    s={0}
    for x in ws:s|={y+x for y in s}
    queries=[]
    for i in range(100):
        target=R.randrange(sum(ws)+100) if i%2 else sum(w for w in ws if R.randrange(2))
        dt,dc,w=bench(lambda:solve(target),20)
        assert bool(w)==(target in s)
        r=dict(id=i,status='ok',count=int(w is not None),expected=int(target in s),query_us=dt,cpu_us=dc)
        if w is not None:
            v,vc,z=bench(lambda:sum(x*b for x,b in zip(ws,w))==target,100);assert z;r.update(verify_us=v,verify_cpu_us=vc,ratio=dt/v)
        queries.append(r)
    return dict(family='suma_subconjuntos',n=n,q=2,status='ok',raw_assignments=2**n,base_solutions=2**n,reachable_sums=len(s),nodes=n+1,bytes=size,index_total_bytes=size,flat_payload_bytes=n*2**n,prepare_us=pre,queries=queries)
def main():
    rows=[]
    def save(r):
        rows.append(r);(ROOT/'resultados_categorias.json').write_text(json.dumps(rows,indent=2));print(r['family'],r['n'],r['status'],r.get('nodes'),r.get('base_solutions'),sum(x['status']=='ok' for x in r['queries']),len(r['queries']),flush=True)
    for f,n,q,b,e,ref,order in old_groups():save(case_group(f,n,q,b,e,ref,order))
    for fn,sizes in [(latin,(3,4)),(nonogram,(4,6,8)),(hamilton,(6,8,10)),(match,(6,10)),(parity,(6,12)),(triangle,(8,20))]:
        for k in sizes:
            f,n,q,b,e,ref,order=fn(k);save(case_group(f,n,q,b,e,ref,order))
    for n in (20,50,100,250):save(subsets(n))
if __name__=='__main__':main()
