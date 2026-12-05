"""DECANTA V11: explicit Boolean relations, certified structural decision.
Schaefer operations + strong backdoors via closure-obstruction hypergraphs.
No claims of general polynomial SAT, no model counting.
"""
from itertools import combinations, product
from collections import deque,Counter,defaultdict
from functools import lru_cache
from time import perf_counter
OPS=('meet','join','majority','xor')
def bitids(m):
    while m:b=m&-m;yield b.bit_length()-1;m^=b
def op_values(op,rows):
    if op=='meet':return rows[0]&rows[1]
    if op=='join':return rows[0]|rows[1]
    a,b,c=rows
    if op=='majority':return (a&b)|(b&c)|(a&c)
    return a^b^c
@lru_cache(maxsize=200000)
def defects(k,rows,op):
    """Minimal disagreement masks of tuples violating an idempotent operation.
    On 2/3-ary ops here, duplicate inputs either yield an input or a 2-ary case
    (which is explicitly checked). All tuples can be unordered, by symmetry.
    """
    S=set(rows);masks=set()
    for a in combinations(rows,2 if op in ('meet','join') else 3):
        if op_values(op,a) not in S:
            m=0
            for b in a[1:]:m|=a[0]^b
            masks.add(m)
    minimal=[]
    for m in sorted(masks,key=lambda x:(x.bit_count(),x)):
        if not any(z&m==z for z in minimal):minimal.append(m)
    return tuple(minimal)
@lru_cache(maxsize=200000)
def classify(k,rows):
    ans=set(op for op in OPS if not defects(k,rows,op))
    if 0 in rows:ans.add('zero')
    if (1<<k)-1 in rows:ans.add('one')
    return frozenset(ans)
def normalize(n,cs):
    out=[]
    for vs,rows in cs:
        vs=tuple(vs);rr=tuple(sorted(set(rows)))
        if len(set(vs))!=len(vs) or any(v<0 or v>=n for v in vs):raise ValueError('scope')
        if any(x<0 or x>=1<<len(vs) for x in rr):raise ValueError('tuple')
        if len(rr)!=(1<<len(vs)):out.append((vs,rr))
    return tuple(out)
def verify(n,cs,w):
    return w is not None and 0<=w<1<<n and all(sum(((w>>v)&1)<<j for j,v in enumerate(vs)) in rr for vs,rr in cs)
def common(cs):
    a=set(OPS+('zero','one'))
    for vs,rr in cs:a&=classify(len(vs),rr)
    return a
def remap(m,vs):return sum(1<<vs[j] for j in bitids(m))
def restrict(cs,pins):
    out=[]
    for vs,rows in cs:
        fixed=[(j,pins[v]) for j,v in enumerate(vs) if v in pins]
        if not fixed:out.append((vs,rows));continue
        idx=[j for j,v in enumerate(vs) if v not in pins]
        rr=tuple(sorted({sum((x>>j&1)<<i for i,j in enumerate(idx)) for x in rows if all((x>>j&1)==v for j,v in fixed)}))
        if len(rr)!=(1<<len(idx)):out.append((tuple(vs[j] for j in idx),rr))
    return tuple(out)
def components(cs):
    """Partition by variable incidence; omit variables with no constraints."""
    par={}
    def root(v):
        par.setdefault(v,v)
        while par[v]!=v:par[v]=par[par[v]];v=par[v]
        return v
    for vs,_ in cs:
        if not vs:continue
        a=root(vs[0])
        for v in vs[1:]:par[root(v)]=a
    g=defaultdict(list)
    for vs,rr in cs:
        g[root(vs[0]) if vs else -1].append((vs,rr))
    return tuple(tuple(x) for x in g.values())
def horn(n,cs,dual=False):
    """Monotone least fixed point; every added bit is forced by all solutions."""
    if dual:cs=tuple((vs,tuple(((1<<len(vs))-1)^r for r in rr)) for vs,rr in cs)
    inc=defaultdict(list)
    for j,(vs,rr) in enumerate(cs):
        for v in vs:inc[v].append(j)
    forced=0;q=deque(range(len(cs)));queued=set(q)
    while q:
        j=q.popleft();queued.remove(j);vs,rr=cs[j]
        a=sum((forced>>v&1)<<i for i,v in enumerate(vs))
        meet=(1<<len(vs))-1;seen=False
        for r in rr:
            if r&a==a:meet&=r;seen=True
        if not seen:return None
        new=remap(meet,vs)&~forced;forced|=new
        for v in bitids(new):
            for i in inc[v]:
                if i not in queued:q.append(i);queued.add(i)
    return forced^((1<<n)-1) if dual else forced
def two_sat(n,cs):
    """Pair/unary projections complete by majority closure; SCC implication graph."""
    g=[[] for _ in range(2*n)];rg=[[] for _ in range(2*n)]
    def edge(a,b):g[a].append(b);rg[b].append(a)
    # Literal node 2*v+b means x_v=b is true.
    for vs,rr in cs:
        if not rr:return None
        for j,v in enumerate(vs):
            allowed={r>>j&1 for r in rr}
            for b in (0,1):
                if b not in allowed:edge(2*v+b,2*v+(1-b))
        for i,j in combinations(range(len(vs)),2):
            allowed={(r>>i&1,r>>j&1) for r in rr};u,v=vs[i],vs[j]
            for a,b in product((0,1),repeat=2):
                if (a,b) not in allowed:edge(2*u+a,2*v+(1-b));edge(2*v+b,2*u+(1-a))
    seen=set();order=[]
    for v in range(2*n):
        if v in seen:continue
        seen.add(v);st=[(v,0)]
        while st:
            a,i=st[-1]
            if i==len(g[a]):order.append(a);st.pop();continue
            b=g[a][i];st[-1]=(a,i+1)
            if b not in seen:seen.add(b);st.append((b,0))
    cid=[-1]*(2*n);c=0
    for v in reversed(order):
        if cid[v]>=0:continue
        cid[v]=c;st=[v]
        while st:
            for b in rg[st.pop()]:
                if cid[b]<0:cid[b]=c;st.append(b)
        c+=1
    if any(cid[2*v]==cid[2*v+1] for v in range(n)):return None
    return sum((cid[2*v+1]>cid[2*v])<<v for v in range(n))
def gauss(rows):
    basis={}
    for a,b in rows:
        while a:
            j=(a&-a).bit_length()-1
            if j not in basis:basis[j]=(a,b);break
            c,d=basis[j];a^=c;b^=d
        if not a and b:return None
    return basis
def affine(n,cs):
    eq=[]
    for vs,rr in cs:
        if not rr:return None
        o=rr[0];basis=gauss((a^o,0) for a in rr)
        # To compute annihilator, reduce pivot variables in descending order for each free basis.
        for f in range(len(vs)):
            if f in basis:continue
            m=1<<f
            for j,(a,b) in sorted(basis.items(),reverse=True):
                if (a&m).bit_count()%2:m|=1<<j
            eq.append((remap(m,vs),(m&o).bit_count()%2))
    basis=gauss(eq)
    if basis is None:return None
    w=0
    for j,(a,b) in sorted(basis.items(),reverse=True):
        if (a&w).bit_count()%2!=b:w|=1<<j
    return w
def dispatch(n,cs,op):
    if any(not rr for vs,rr in cs):return None
    if op=='zero':return 0
    if op=='one':return (1<<n)-1
    if op=='meet':return horn(n,cs)
    if op=='join':return horn(n,cs,True)
    if op=='majority':return two_sat(n,cs)
    if op=='xor':return affine(n,cs)
    raise ValueError(op)
def direct(n,cs):
    if any(not rr for vs,rr in cs):return 'unsat',None,('empty',)
    w=0;routes=[]
    for comp in components(cs):
        a=common(comp)
        if not a:return 'unknown',None,tuple(routes)
        op=next(x for x in ('zero','one','meet','join','majority','xor') if x in a)
        z=dispatch(n,comp,op);routes.append(op)
        if z is None:return 'unsat',None,tuple(routes)
        mask=0
        for vs,_ in comp:
            for v in vs:mask|=1<<v
        w|=z&mask
    assert verify(n,cs,w)
    return 'sat',w,tuple(routes)
def hypergraph(cs,op):
    return tuple(sorted({remap(m,vs) for vs,rr in cs for m in defects(len(vs),rr,op)},key=lambda x:(x.bit_count(),x)))
def hitting(edges,k):
    """Exact bounded-search tree, O(d^k poly(explicit input))."""
    if not edges:return 0
    if not k:return None
    packed=0;lb=0
    for e in edges:
        if not packed&e:packed|=e;lb+=1
        if lb>k:return None
    edge=min(edges,key=int.bit_count)
    cnt=Counter(v for e in edges for v in bitids(e))
    for v in sorted(bitids(edge),key=lambda v:(-cnt[v],v)):
        a=hitting(tuple(e for e in edges if not (e>>v&1)),k-1)
        if a is not None:return a|(1<<v)
    return None
def best_cut(cs,k):
    hg={op:hypergraph(cs,op) for op in OPS}
    for j in range(k+1):
        for op in OPS:
            a=hitting(hg[op],j)
            if a is not None:return op,a
    return None
def solve(n,cs,k=4,adaptive=1):
    """Decision, not count. Certified complete for recognized leaf classes;
    UNKNOWN if no attempted cut proves either answer.
    """
    cs=normalize(n,cs);t=perf_counter();st,w,r=direct(n,cs)
    if st!='unknown':return st,w,dict(route='direct',leaves=r,seconds=perf_counter()-t)
    cert=best_cut(cs,k) if k>=0 else None
    if cert:
        op,B=cert;vs=tuple(bitids(B));total=0
        for bits in range(1<<len(vs)):
            p={v:bits>>i&1 for i,v in enumerate(vs)}
            sub=restrict(cs,p);assert all(op in classify(len(s),rr) for s,rr in sub)
            z=dispatch(n,sub,op);total+=1
            if z is not None:
                w=(z&~B)|remap(bits,vs);assert verify(n,cs,w)
                return 'sat',w,dict(route='fixed_backdoor',op=op,k=len(vs),branches=total,seconds=perf_counter()-t)
        return 'unsat',None,dict(route='fixed_backdoor',op=op,k=len(vs),branches=total,seconds=perf_counter()-t)
    # A strong heterogeneous certificate of depth 1 (or recursive with small cap).
    # Candidate guard vars ranked by frequency of local closure violations.
    if adaptive>0:
        ctr=Counter(v for op in OPS for e in hypergraph(cs,op) for v in bitids(e))
        for v,_ in ctr.most_common(8):
            sub=[solve(n,restrict(cs,{v:b}),k=-1,adaptive=adaptive-1) for b in (0,1)]
            if all(s!='unknown' for s,_,_ in sub):
                for b,(s,z,_) in enumerate(sub):
                    if s=='sat':
                        z=(z&~(1<<v))|(b<<v);assert verify(n,cs,z)
                        return 'sat',z,dict(route='heterogeneous',guard=v,branches=[x[2] for x in sub],seconds=perf_counter()-t)
                return 'unsat',None,dict(route='heterogeneous',guard=v,branches=[x[2] for x in sub],seconds=perf_counter()-t)
            # Positive from even one branch is safe, but report as weak certificate.
            for b,(s,z,_) in enumerate(sub):
                if s=='sat':
                    z=(z&~(1<<v))|(b<<v);assert verify(n,cs,z)
                    return 'sat',z,dict(route='weak_branch',guard=v,branches=[x[2] for x in sub],seconds=perf_counter()-t)
    return 'unknown',None,dict(route='unrecognized',seconds=perf_counter()-t)
