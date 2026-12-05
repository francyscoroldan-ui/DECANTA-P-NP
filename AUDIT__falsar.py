"""Adversarial audit of unchanged DECANTA V10, reproducible with Python stdlib."""
import sys,json,random,itertools,time,collections,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'decanta_v10'))
from polinomios import *
from cociente import Quotient,choose,vectorize,remap,ranges,rank_profile
from cuadraticas import one,count,system,signed
from puerta import solve as cut_solve,find as cut_find
from motor10 import solve as motor_solve
from hibrido import solve as hybrid_solve
from sindrome import Syndrome
from consulta import Prepared
from residual import Budget
result={}
def save():
    (HERE/'resultados.json').write_text(json.dumps(result,indent=2))
def report(key,data):
    result[key]=data;save();print(key,data if not isinstance(data,list) else len(data),flush=True)
def truth(n,p):
    return {x for x in range(1<<n) if not sum((m&x)==m for m in p)%2}
def truthset(n,ps):
    z=set(range(1<<n))
    for p in ps:z &= truth(n,p)
    return z
def wbits(w):return sum(v<<i for i,v in enumerate(w))
def check(ans,valid):
    a,w=ans
    assert a==len(valid),(a,len(valid))
    assert (w is None if a==0 else wbits(w) in valid)
def cube(d):
    n=1<<d
    edges=[(u,u^(1<<j)) for u in range(n) for j in range(d) if not u>>j&1]
    ps=tuple(frozenset((0,1<<u,1<<v,(1<<u)|(1<<v))) for u,v in edges)
    return n,edges,ps
def adjlist(n,edges):
    adj=[0]*n
    for u,v in edges:adj[u]|=1<<v;adj[v]|=1<<u
    return adj
def brute_count(n,edges):
    adj=adjlist(n,edges)
    from functools import lru_cache
    @lru_cache(None)
    def recur(m):
        if not m:return 1
        v=max((i for i in range(n) if m>>i&1),key=lambda v:(adj[v]&m).bit_count())
        r=m^(1<<v)
        return recur(r)+recur(r&~adj[v])
    a=recur((1<<n)-1);return a,recur.cache_info().currsize
def exact_width(n,adj,past):
    fut=((1<<n)-1)^past
    # All independent zero sets in past, each determines forced ones in future.
    # Distinct forced sets => distinct residual languages (test a single future zero).
    res=set()
    def rec(rem,forced):
        if not rem:res.add(forced);return
        b=rem&-rem;v=b.bit_length()-1;rest=rem^b
        rec(rest,forced);rec(rest&~adj[v],forced|(adj[v]&fut))
    rec(past,0);return len(res)
def match_size(n,edges,past):
    adj=adjlist(n,edges)
    cross=[(u,v) for u,v in edges if bool(past>>u&1)!=bool(past>>v&1)]
    forbidden=0;k=0
    for u,v in cross:
        if forbidden&((1<<u)|(1<<v)):continue
        forbidden|=adj[u]|adj[v]|(1<<u)|(1<<v);k+=1
    return k
# Exhaust all balanced partitions (not only orders selected by planner).
rows=[]
for d in (2,3,4):
    n,e,p=cube(d);adj=adjlist(n,e);width_hist=collections.Counter();mi=None
    for S in itertools.combinations(range(n),n//2):
        past=sum(1<<i for i in S);w=exact_width(n,adj,past);k=match_size(n,e,past)
        assert w>=1<<k
        width_hist[w]+=1
        if mi is None or w<mi[0]:mi=(w,S)
    rows.append(dict(n=n,balanced_cuts=sum(width_hist.values()),min_width=mi[0],max_width=max(width_hist),min_cut=mi[1],histogram=dict(width_hist)))
report('all_balanced_cuts',rows)
# Compare actual compiler against independent exact count, plus hidden unique solution.
rows=[]
for d in (2,3,4,5,6,7):
    n,e,p=cube(d);adj=adjlist(n,e);order=tuple(range(n));expected=None
    if n<=32:expected,oracle_states=brute_count(n,e)
    mid=exact_width(n,adj,(1<<(n//2))-1) if n<=32 else None
    for unique in (False,True):
        ps=p+((frozenset((0,(1<<n)-1)),) if unique else ())
        start=time.perf_counter();r=dict(n=n,eqs=len(ps),unique=unique,mid_width_graph=mid,mathematical_min_width_at_mid=(1 if unique else mid),expected=(1 if unique else expected))
        try:
            q=Quotient(n,ps,order,cap=30000,seconds=1.2,rank_cap=300000)
            a,w=q.query(count=True);assert (1 if unique else expected) is None or a==(1 if unique else expected)
            assert w and all(not evalp(z,wbits(w)) for z in ps)
            r.update(status='ok',count=a,**q.stats)
            if mid is not None:assert len(q.layers[n//2])==(1 if unique else mid)
        except Budget as ex:r.update(status='budget',reason=str(ex))
        r['elapsed']=time.perf_counter()-start
        rows.append(r);print('compile',n,unique,r['status'],r.get('peak_raw'),r.get('peak_minimal'),r.get('reason'),flush=True)
    result['cubes']=rows;save()
# Full portfolio: count vs easy witness; do not infer wrong result from timeout.
rows=[]
for d in (3,4,5,6,7,8):
    n,e,p=cube(d)
    t=time.perf_counter();assert all(not evalp(z,(1<<n)-1) for z in p);verify=time.perf_counter()-t
    for unique in (False,True):
        ps=p+((frozenset((0,(1<<n)-1)),) if unique else ())
        t=time.perf_counter();r=dict(n=n,unique=unique,eqs=len(ps),verify_seconds=verify)
        try:
            (a,w),st=motor_solve(n,ps,seconds=1,cap=30000);assert a>0 and all(not evalp(z,wbits(w)) for z in ps)
            if unique:assert a==1
            elif n<=32:assert a==brute_count(n,e)[0]
            r.update(status='ok',count=a,route=st['route'])
        except Budget as ex:r.update(status='budget',reason=str(ex))
        r['seconds']=time.perf_counter()-t;rows.append(r)
        print('portfolio',n,unique,r['status'],r.get('route'),r.get('reason'),flush=True)
    result['portfolio']=rows;save()
# Actual falsification of code contract with repeated table rows (dedup should be harmless).
bad=[]
for q in (2,3,4):
    tabs=[((0,),tuple((0,) for _ in range(q)))]
    (a,w),info=hybrid_solve(1,q,tabs)
    bad.append(dict(q=q,table=tabs,expected=1,returned=a,witness=w,route=info['route']))
report('duplicate_rows_bug',bad)
# Search correctness failures, including degenerate systems, dense high degree and UNSAT.
R=random.Random(20261205);ctr=collections.Counter();failure=[]
def ensure(name,f):
    try:f();ctr[name]+=1
    except (AssertionError,ValueError,IndexError,KeyError) as ex:
        failure.append(dict(test=name,error=repr(ex),context=context));print('FAIL',failure[-1],flush=True)
# all unordered pairs (including equal) of 3-bit ANFs, existential projection
allps=[frozenset(m for m in range(8) if z>>m&1) for z in range(256)]
tab=[truth(3,p) for p in allps]
for i,p in enumerate(allps):
    for j in range(i+1):
        qq=allps[j];context=dict(p=i,q=j)
        def run():
            valid={x>>1 for x in tab[i]&tab[j]}
            proj=project_one((p,qq),0)
            found={x for x in range(4) if all(not evalp(z,x<<1) for z in proj)}
            assert valid==found
        ensure('existential_projection',run)
# all 4-variable quadratics, every coefficient (2^11)
mon=[m for m in range(16) if m.bit_count()<=2]
for i in range(1<<len(mon)):
    p=frozenset(m for j,m in enumerate(mon) if i>>j&1);context=dict(p=i)
    ensure('quadratic_pair',lambda:check(one(4,p)[:2],truth(4,p)))
# General random ANFs with unbiased generated terms, small independent oracle.
for j in range(1200):
    n=R.randrange(0,9);m=R.randrange(0,7);maxdeg=R.randrange(0,n+1)
    terms=[z for z in range(1<<n) if z.bit_count()<=maxdeg]
    ps=tuple(frozenset(R.sample(terms,R.randrange(min(25,len(terms))+1))) for _ in range(m))
    valid=truthset(n,ps);order=list(range(n));R.shuffle(order)
    context=dict(n=n,ps=[sorted(p) for p in ps],order=order)
    def rq():
        q=Quotient(n,ps,order,seconds=10);check(q.query(count=True),valid)
        # Every layer minimal, independent truth-language enumeration.
        if not valid:
            assert q.root==-1;return
        for i in range(n):
            past=order[:i];future=order[i:]
            languages=collections.defaultdict(set)
            for bits in valid:
                prefix=tuple(bits>>k&1 for k in past)
                suffix=tuple(bits>>k&1 for k in future)
                languages[prefix].add(suffix)
            assert len(q.layers[i])==len({frozenset(x) for x in languages.values()})
        pin={i:R.randrange(2) for i in range(n) if R.random()<.4}
        target={x for x in valid if all(x>>i&1==z for i,z in pin.items())}
        check(q.query(pin,count=True),target)
        a,w=Prepared(q,width_cap=256,entries_cap=1000000).query(pin)
        assert bool(a)==bool(target) and (not a or wbits(w) in target)
    try:ensure('quotient_and_prepared',rq)
    except Budget:ctr['prepared_budget']+=1
    ensure('motor',lambda:check(motor_solve(n,ps,seconds=5)[0],valid))
    if all(deg(p)<=2 for p in ps):
        ensure('quadratic_system',lambda:check(system(n,ps,seconds=5)[:2],valid))
    else:
        cut=cut_find(ps,4)
        if cut is not None:ensure('degree_cut',lambda:check(cut_solve(n,ps,cut,seconds=5)[:2],valid))
    if j%200==199:print('random',j+1,dict(ctr),flush=True)
report('correctness',dict(passed=dict(ctr),failures=failure))
