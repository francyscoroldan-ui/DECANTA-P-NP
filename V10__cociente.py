"""Ordered quotient of connected Boolean polynomial systems.
States store *only* prior-dependent terms of residual vector ANF.
No learning, no enumeration of entire assignments.
"""
from polinomios import bitids,support,evalp,Budget
from frontera import Frontier
from time import perf_counter
from itertools import accumulate
from collections import defaultdict

def vectorize(ps):
    terms={};rhs=0
    for j,p in enumerate(ps):
        b=1<<j
        for m in p:
            if m:terms[m]=terms.get(m,0)|b
            else:rhs|=b
    return terms,rhs

def remap(terms,order):
    pos={v:i for i,v in enumerate(order)}
    return {sum(1<<pos[v] for v in bitids(m)):c for m,c in terms.items()}

def ranges(n,terms,m):
    ends=[0]*n;starts=[[] for _ in range(n)]
    lo=[n]*m;hi=[-1]*m;diff=[0]*(n+1)
    for mask,c in terms.items():
        a=(mask&-mask).bit_length()-1;b=mask.bit_length()-1
        starts[a].append((mask^(1<<a),c))
        if a<b:diff[a+1]+=1;diff[b+1]-=1
        for j in bitids(c):lo[j]=min(lo[j],a);hi[j]=max(hi[j],b)
    eqdiff=[0]*(n+1)
    for j,(a,b) in enumerate(zip(lo,hi)):
        if b>=0:ends[b]|=1<<j
        if a<b:eqdiff[a+1]+=1;eqdiff[b+1]-=1
    op=list(accumulate(diff));act=list(accumulate(eqdiff))
    return starts,ends,lo,hi,[a+b for a,b in zip(op,act)],op,act

def add(d,m,c):
    if not c:return
    v=d.get(m,0)^c
    if v:d[m]=v
    elif m in d:del d[m]

def rank_vectors(rows):
    # Sparse row reduction over slots (future monomial, equation number).
    basis={}
    for v in rows:
        v=dict(v)
        while v:
            m=max(v);j=v[m].bit_length()-1;key=(m,j)
            if key not in basis:basis[key]=v;break
            for a,c in basis[key].items():add(v,a,c)
    return len(basis)

def rank_profile(n,terms,lo,hi,cap=10000000):
    """Exact structural rank upper bound for residual vectors, every cut.
    Polynomial in explicit input, but omit if conservative operation cap exceeded.
    """
    if (n+1)*len(terms)>cap:return None
    result=[]
    for i in range(n+1):
        mask=(1<<i)-1
        active=sum(1<<j for j,(a,b) in enumerate(zip(lo,hi)) if a<i<=b)
        groups={}
        for x,c in terms.items():
            c&=active
            p=x&mask
            if c and p:add(groups.setdefault(p,{}),x^p,c)
        result.append(rank_vectors(groups.values()))
    return result

def orders(n,ps):
    """Candidate order from monomial adjacency and small local equation scopes."""
    adj=[set() for _ in range(n)]
    def star(vs):
        if len(vs)>1:
            a=vs[0]
            for b in vs[1:]:adj[a].add(b);adj[b].add(a)
    # Coefficients are explicit; don't clique-expand high-degree/global constraints.
    terms,_=vectorize(ps)
    for m in terms:star(tuple(bitids(m)))
    for p in ps:
        v=tuple(bitids(support(p)))
        if len(v)<=8:star(v)
    seen=set();walk=[]
    for v in sorted(range(n),key=lambda v:(len(adj[v]),v)):
        if v in seen:continue
        stack=[v]
        while stack:
            a=stack.pop()
            if a in seen:continue
            seen.add(a);walk.append(a)
            stack.extend(sorted(adj[a]-seen,key=lambda v:(len(adj[v]),v),reverse=True))
    nat=tuple(range(n));walk=tuple(walk)
    return list(dict.fromkeys((nat,nat[::-1],walk,walk[::-1])))

def choose(n,ps,rank_cap=2000000):
    raw,_=vectorize(ps);candidates=[]
    for o in orders(n,ps):
        t=remap(raw,o);st,en,lo,hi,b,op,act=ranges(n,t,len(ps))
        r=rank_profile(n,t,lo,hi,cap=rank_cap)
        cert=r if r is not None else b
        candidates.append((max(cert),sum(1<<x for x in cert),o, r is not None))
    best=min(candidates)
    return best[2],dict(candidate_orders=len(candidates),selected_bound=best[0],natural_bound=candidates[0][0],order_rank_exact=best[3])

class Quotient(Frontier):
    def __init__(self,n,ps,order=None,cap=250000,seconds=8,rank_cap=2000000):
        t0=perf_counter();self.n=n;self.q=2;ps=tuple(ps)
        if order is None:order,choice=choose(n,ps,rank_cap)
        else:choice={}
        self.order=tuple(order);assert sorted(self.order)==list(range(n))
        raw,rhs=vectorize(ps);terms=remap(raw,self.order)
        starts,ends,lo,hi,bounds,opened,active=ranges(n,terms,len(ps))
        rank=rank_profile(n,terms,lo,hi,rank_cap)
        cert=rank if rank is not None else bounds
        if any((rhs>>j)&1 and b<0 for j,b in enumerate(hi)):
            self.root=-1;self.layers=tuple(() for _ in range(n));self.stats=dict(nodes=0,peak_raw=0,peak_minimal=0,seconds=perf_counter()-t0,**choice);return
        # State consists of a sorted sparse dictionary of residual coefficients.
        # The same yet-unstarted polynomial is common to the whole layer.
        states=[((0,rhs),) if rhs else ()];layers=[];profile=[1];total=1;term_visits=0;max_delta=0
        for i in range(n):
            if perf_counter()-t0>seconds:raise Budget('quotient time')
            b=1<<i;new=[];lookup={};edges=[];end=ends[i];first=starts[i]
            for s in states:
                e=[];a0={};a1={}
                for m,c in s:
                    term_visits+=1
                    if m&b:add(a1,m^b,c)
                    else:add(a0,m,c);add(a1,m,c)
                for m,c in first:add(a1,m,c)
                term_visits+=len(first)
                for d in (a0,a1):
                    if d.get(0,0)&end:e.append(-1);continue
                    # Finished equations have no future terms; their constant must be zero.
                    k=tuple(sorted(d.items()))
                    if k not in lookup:lookup[k]=len(new);new.append(k)
                    e.append(lookup[k]);max_delta=max(max_delta,len(k))
                edges.append(tuple(e))
                if total+len(new)>cap:raise Budget('quotient states')
            states=new;layers.append(edges);profile.append(len(states));total+=len(states)
            assert len(states)<=1<<cert[i+1],(i,len(states),cert[i+1])
        assert all(not s for s in states)
        # Reachable nonempty languages are minimized exactly (layered, fixed order).
        classes=[0]*len(states);reduced=[];mins=[len(states)]
        for layer in reversed(layers):
            ids=[];nxt=[];index={}
            for e in layer:
                k=tuple(-1 if z<0 else classes[z] for z in e)
                if k==(-1,-1):ids.append(-1);continue
                if k not in index:index[k]=len(nxt);nxt.append(k)
                ids.append(index[k])
            classes=ids;reduced.append(tuple(nxt));mins.append(len(nxt))
        self.root=classes[0] if n else (0 if states else -1)
        self.layers=tuple(reversed(reduced))
        self.stats=dict(peak_raw=max(profile),raw_states=total,nodes=sum(map(len,self.layers))+bool(states),peak_minimal=max(mins),
                        rank_bound=max(cert),rank_computed=rank is not None,range_bound=max(bounds),open_terms_peak=max(opened),
                        active_equations_peak=max(active),term_visits=term_visits,max_delta_terms=max_delta,seconds=perf_counter()-t0,**choice)
