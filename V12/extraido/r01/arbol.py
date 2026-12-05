"""DECANTA independent branch: exact join-forest DP + computed running-intersection repair.
Explicit finite relations. No universal tractability claim."""
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

def normalize(n,q,cs):
    if n<0 or q<1:raise ValueError('domain')
    out=[]
    for vs,rs in cs:
        vs=tuple(vs)
        if len(vs)!=len(set(vs)) or any(not 0<=v<n for v in vs):raise ValueError('scope')
        rows=tuple(sorted(set(tuple(r) for r in rs)))
        if any(len(r)!=len(vs) or any(not 0<=v<q for v in r) for r in rows):raise ValueError('row')
        out.append((vs,rows))
    return tuple(out)

def forest(n,cs):
    """Maximum-weight spanning forest of positive scope intersections (Kruskal)."""
    occ=defaultdict(list)
    for i,(vs,_) in enumerate(cs):
        for v in vs:occ[v].append(i)
    weights=Counter()
    for ids in occ.values():
        for i,j in combinations(ids,2):weights[i,j]+=1
    p=list(range(len(cs)));sz=[1]*len(cs)
    def root(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    adj=[[] for _ in cs];remaining={v:len(ids)-1 for v,ids in occ.items()};scopes=[set(vs) for vs,_ in cs]
    w=0
    for (i,j),weight in sorted(weights.items(),key=lambda x:(-x[1],x[0])):
        a,b=root(i),root(j)
        if a==b:continue
        if sz[a]<sz[b]:a,b=b,a
        p[b]=a;sz[a]+=sz[b];w+=weight
        sep=tuple(sorted(scopes[i]&scopes[j]));assert len(sep)==weight
        adj[i].append((j,sep));adj[j].append((i,sep))
        for v in sep:remaining[v]-=1
    assert all(d>=0 for d in remaining.values())
    target=sum(len(v)-1 for v in occ.values());assert target-w==sum(remaining.values())
    # root forest; parents precede children, so reversal gives bottom-up order.
    order=[];parents=[-2]*len(cs);seps=[()] * len(cs);roots=[]
    for i in range(len(cs)):
        if parents[i]!=-2:continue
        roots.append(i);parents[i]=-1;stack=[i]
        while stack:
            v=stack.pop();order.append(v)
            for u,sep in adj[v]:
                if u==parents[v]:continue
                assert parents[u]==-2
                parents[u]=v;seps[u]=sep;stack.append(u)
    bad=tuple(sorted(v for v,d in remaining.items() if d))
    return dict(order=order,parents=parents,seps=seps,roots=roots,bad=bad,deficit=target-w,weight=w,occ=occ)

def evaluate(n,q,cs,info,pins):
    """Count completions conditional on pins; weighted natural joins, no enumeration of global tuples."""
    order,pa,sep,roots=[info[s] for s in ('order','parents','seps','roots')]
    children=[[] for _ in cs];idx=[{v:j for j,v in enumerate(vs)} for vs,_ in cs]
    free_sep=[tuple(v for v in s if v not in pins) for s in sep]
    for i,p in enumerate(pa):
        if p>=0:children[p].append(i)
    count=[None]*len(cs);choice=[None]*len(cs)
    for i in reversed(order):
        vs,rows=cs[i];ix=idx[i]
        local_pins=[(ix[v],pins[v]) for v in vs if v in pins]
        out=defaultdict(int);wit={}
        for r in rows:
            if any(r[j]!=b for j,b in local_pins):continue
            val=1
            for j in children[i]:
                key=tuple(r[ix[v]] for v in free_sep[j])
                val*=count[j].get(key,0)
                if not val:break
            if val:
                key=tuple(r[ix[v]] for v in free_sep[i])
                out[key]+=val;wit.setdefault(key,r)
        count[i]=out;choice[i]=wit
    total=q**(n-len(info['occ']))
    for i in roots:total*=count[i].get((),0)
    if not total:return 0,None
    witness=[None]*n
    for v,b in pins.items():witness[v]=b
    for i in order:
        key=tuple(witness[v] for v in free_sep[i]);row=choice[i][key]
        for v,b in zip(cs[i][0],row):
            if witness[v] is not None:assert witness[v]==b
            witness[v]=b
    return total,tuple(0 if x is None else x for x in witness)

def solve(n,q,cs,cap=4):
    t=perf_counter();cs=normalize(n,q,cs)
    if any(not rows for _,rows in cs):
        return 0,None,dict(status='exact',reason='empty_relation',seconds=perf_counter()-t)
    info=forest(n,cs);bad=info['bad']
    stat=dict(deficit=info['deficit'],repair_size=len(bad),repair=bad,forest_weight=info['weight'],recognition_seconds=perf_counter()-t)
    if len(bad)>cap:return None,None,dict(stat,status='unknown',seconds=perf_counter()-t)
    total=0;w=None
    for bits in product(range(q),repeat=len(bad)):
        value,ww=evaluate(n,q,cs,info,dict(zip(bad,bits)))
        total+=value
        if w is None:w=ww
    if w is not None:
        assert all(tuple(w[v] for v in vs) in rows for vs,rows in cs)
    return total,w,dict(stat,status='exact',branches=q**len(bad),seconds=perf_counter()-t)
