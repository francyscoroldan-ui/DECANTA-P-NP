"""V8: exact residual quotient + decomposable products + GF(2) projection.
No learning data. Count and verified witness, not necessarily shortest representation.
Python standard library. Inputs: finite tables and optional compact XOR equations.
"""
from functools import lru_cache
from collections import Counter
from time import perf_counter
from itertools import product
import sys
sys.setrecursionlimit(max(sys.getrecursionlimit(),10000))
class Budget(Exception):pass
class Contradiction(Exception):pass

def parity(x):return x.bit_count()&1
def bitids(m):
    while m:
        low=m&-m;yield low.bit_length()-1;m^=low
def maskof(vs):return sum(1<<i for i in vs)
def remap_mask(m,ids):return sum(1<<ids[i] for i in bitids(m))
def row_number(row):return sum(v<<i for i,v in enumerate(row))
def sub_bit(m,j):return (m&((1<<j)-1))|((m>>(j+1))<<j)

@lru_cache(maxsize=4096)
def simplify(q,vs,rows):
    """Remove coordinates when the relation contains full fibers on that coordinate."""
    if not rows:raise Contradiction
    vs=tuple(vs);rows=tuple(rows)
    i=0
    while i<len(vs):
        projected=tuple(sorted({a[:i]+a[i+1:] for a in rows}))
        if len(rows)==q*len(projected):
            vs=vs[:i]+vs[i+1:];rows=projected
        else:i+=1
    return vs,rows

def table_normalize(q,tabs):
    # Normalize scope and relation; repeated scope intersection; remove tautologies.
    cur=[]
    for vs,rows in tabs:
        vs=tuple(vs);rows=tuple(sorted(set(tuple(r) for r in rows)))
        if len(vs)!=len(set(vs)) or any(not isinstance(v,int) or v<0 for v in vs):raise ValueError('scope')
        if any(len(r)!=len(vs) or any(not isinstance(x,int) or not 0<=x<q for x in r) for r in rows):raise ValueError('row')
        if tuple(sorted(vs))!=tuple(vs):
            order=sorted(range(len(vs)),key=lambda j:vs[j]);vs=tuple(vs[j] for j in order)
            rows=tuple(sorted({tuple(a[j] for j in order) for a in rows}))
        vs,rows=simplify(q,tuple(vs),tuple(rows))
        if vs:cur.append((vs,rows))
    while True:
        merged={}
        for vs,rows in cur:
            if vs in merged:merged[vs]&=set(rows)
            else:merged[vs]=set(rows)
        out=[]
        for vs,rows in merged.items():
            vs,rows=simplify(q,vs,tuple(sorted(rows)))
            if vs:out.append((vs,rows))
        if len(out)==len({vs for vs,_ in out}):return tuple(sorted(out))
        cur=out

def rref(eqs):
    """Canonical reduced GF(2) row space with increasing least pivot index."""
    basis={}
    for a,b in eqs:
        while a:
            p=(a&-a).bit_length()-1
            if p not in basis:basis[p]=(a,b);break
            x,y=basis[p];a^=x;b^=y
        if not a and b:raise Contradiction
    piv=sorted(basis)
    for j in range(len(piv)-1,-1,-1):
        p=piv[j];a,b=basis[p]
        for h in piv[:j]:
            c,d=basis[h]
            if c>>p&1:basis[h]=(c^a,d^b)
    return tuple(basis[p] for p in piv)

@lru_cache(maxsize=4096)
def affine_table(k,rows):
    """Recognize affine relation exactly: translate by first row; rank/cardinality test."""
    if k>10:return None
    origin=row_number(rows[0])
    span=rref((row_number(a)^origin,0) for a in rows)
    if len(rows)!=1<<len(span):return None
    piv={(a&-a).bit_length()-1 for a,b in span}
    eq=[]
    for free in range(k):
        if free in piv:continue
        m=1<<free
        for a,b in span:
            p=(a&-a).bit_length()-1
            if a>>free&1:m|=1<<p
        eq.append((m,parity(m&origin)))
    return tuple(eq)

def components(n,tabs,eqs):
    parent=list(range(n))
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    def join(vs):
        if not vs:return
        r=find(vs[0])
        for i in vs[1:]:parent[find(i)]=r
    for vs,_ in tabs:join(vs)
    for a,b in eqs:join(tuple(bitids(a)))
    groups={}
    for i in range(n):groups.setdefault(find(i),[]).append(i)
    return tuple(tuple(v) for v in groups.values())

def restrict(comp,tabs,eqs):
    ids={v:i for i,v in enumerate(comp)}
    m=maskof(comp)
    return (tuple((tuple(ids[i] for i in vs),rows) for vs,rows in tabs if vs[0] in ids),
            tuple((remap_mask(a,ids),b) for a,b in eqs if a&m))

def condition(v,x,tabs,eqs):
    out=[]
    for vs,rows in tabs:
        if v not in vs:
            out.append((tuple(i-(i>v) for i in vs),rows));continue
        j=vs.index(v);rr=tuple(a[:j]+a[j+1:] for a in rows if a[j]==x)
        if not rr:raise Contradiction
        out.append((tuple(i-(i>v) for i in vs if i!=v),rr))
    return tuple(out),tuple((sub_bit(a,v),b^((a>>v&1)*x)) for a,b in eqs)

class Engine:
    def __init__(self,q,cache=True,split=True,affine=True,limit=100000,seconds=5):
        self.q=q;self.cache_on=cache;self.split=split;self.affine=affine and q==2
        self.memo={};self.stats=Counter();self.limit=limit;self.seconds=seconds
    def run(self,n,tables,xors=()):
        if xors and not self.affine:raise ValueError('compact XOR needs affine mode')
        if not 2<=self.q:raise ValueError('domain')
        for vs,rows in tables:
            assert len(set(vs))==len(vs) and all(0<=i<n for i in vs)
            assert all(len(a)==len(vs) and all(0<=v<self.q for v in a) for a in rows)
        for a,b in xors:assert 0<=a<1<<n and b in (0,1)
        self.start=perf_counter()
        ans=self.go(n,tuple((tuple(vs),tuple(sorted(set(rows)))) for vs,rows in tables),tuple(xors))
        self.stats['memo_entries']=len(self.memo)
        return ans,dict(self.stats)
    def go(self,n,tabs,eqs):
        st=self.stats;st['calls']+=1
        if st['calls']>self.limit or perf_counter()-self.start>self.seconds:raise Budget('calls/time')
        try:
            tabs=table_normalize(self.q,tabs)
            if self.affine:
                t=[];e=list(eqs)
                for vs,rows in tabs:
                    a=affine_table(len(vs),rows)
                    if a is None:t.append((vs,rows))
                    else:
                        st['affine_tables']+=1
                        e.extend((sum(1<<vs[j] for j in bitids(m)),b) for m,b in a)
                tabs=tuple(t);eqs=rref(e)
        except Contradiction:
            st['contradictions']+=1;return 0,None
        key=(n,tabs,eqs)
        if self.cache_on and key in self.memo:
            st['hits']+=1;return self.memo[key]
        st['states']+=1
        result=self.compute(n,tabs,eqs)
        if self.cache_on:self.memo[key]=result
        return result
    def compute(self,n,tabs,eqs):
        st=self.stats
        if not tabs and not eqs:return self.q**n,(0,)*n
        if self.affine:
            # Existentially eliminate all variables absent from nonlinear tables.
            shared=sorted({v for vs,_ in tabs for v in vs})
            pure=sorted(set(range(n))-set(shared))
            if pure:
                e=list(eqs);pivots=[]
                for v in pure:
                    j=next((i for i,(a,b) in enumerate(e) if a>>v&1),None)
                    if j is None:continue
                    a,b=e.pop(j);pivots.append((v,a,b))
                    e=[(c^a,d^b) if c>>v&1 else (c,d) for c,d in e]
                ids={v:i for i,v in enumerate(shared)}
                tt=tuple((tuple(ids[v] for v in vs),rows) for vs,rows in tabs)
                ee=tuple((remap_mask(a,ids),b) for a,b in e)
                freedom=len(pure)-len(pivots)
                st['projected']+=len(pure);st['affine_pivots']+=len(pivots);st['free_eliminated']+=freedom
                count,w=self.go(len(shared),tt,ee)
                if not count:return 0,None
                value=sum(x<<v for v,x in zip(shared,w))
                for v,a,b in reversed(pivots):
                    if parity(a&value)!=b:value|=1<<v
                return count<<freedom,tuple(value>>i&1 for i in range(n))
        if self.split:
            comps=components(n,tabs,eqs)
            if len(comps)>1:
                st['splits']+=1;st['components']+=len(comps)
                count=1;witness=[0]*n
                for comp in comps:
                    t,e=restrict(comp,tabs,eqs)
                    c,w=self.go(len(comp),t,e)
                    if not c:return 0,None
                    count*=c
                    for i,x in zip(comp,w):witness[i]=x
                return count,tuple(witness)
        # Unary supports and deterministic branching; no predicted prune.
        domain=[(1<<self.q)-1]*n;deg=[0]*n
        for vs,rows in tabs:
            for j,v in enumerate(vs):
                domain[v]&=sum(1<<x for x in {a[j] for a in rows});deg[v]+=1
        for a,b in eqs:
            for v in bitids(a):deg[v]+=1
            if a.bit_count()==1:domain[a.bit_length()-1]&=1<<b
        if not all(domain):return 0,None
        # low degree among ties exposes repeatable frontier contexts; no training.
        v=min(range(n),key=lambda i:(domain[i].bit_count(),deg[i],i))
        count=0;witness=None
        for x in bitids(domain[v]):
            try:t,e=condition(v,x,tabs,eqs)
            except Contradiction:continue
            c,w=self.go(n-1,t,e)
            if c:
                count+=c
                if witness is None:witness=w[:v]+(x,)+w[v:]
        return count,witness

def verify(n,q,tabs,eqs,w):
    return w is not None and len(w)==n and all(0<=x<q for x in w) and all(tuple(w[i] for i in vs) in rows for vs,rows in tabs) and all(sum(w[i] for i in bitids(a))%2==b for a,b in eqs)
