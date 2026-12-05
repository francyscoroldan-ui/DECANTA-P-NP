"""Certified affine quotient: exact minimal nonempty frontier width for Hx=b.
Combine parity syndromes and local relation frontiers. No samples used to construct.
"""
from frontera import Frontier
from residual import bitids,Budget
from time import perf_counter

def insert(basis,m):
    while m:
        p=(m&-m).bit_length()-1
        if p not in basis:basis[p]=m;return True
        m^=basis[p]
    return False
def contains(basis,m):
    while m:
        p=(m&-m).bit_length()-1
        if p not in basis:return False
        m^=basis[p]
    return True
def bases(columns):
    n=len(columns);suffix=[{}]*(n+1);b={};snapshot={}
    for i in range(n-1,-1,-1):
        if insert(b,columns[i]):snapshot=b.copy()
        suffix[i]=snapshot
    pre=[0];b={}
    for c in columns:
        insert(b,c);pre.append(len(b))
    total=pre[-1]
    return suffix,[pre[i]+len(suffix[i])-total for i in range(n+1)],total
def column_form(n,eqs,order):
    col=[0]*n;rhs=0;rank={v:i for i,v in enumerate(order)}
    for j,(m,b) in enumerate(eqs):
        for v in bitids(m):col[rank[v]]|=1<<j
        rhs|=b<<j
    return col,rhs

class Syndrome(Frontier):
    def __init__(self,n,tables,eqs,order=None,cap=250000,seconds=15):
        self.n=n;self.q=2;self.order=tuple(range(n) if order is None else order)
        assert sorted(self.order)==list(range(n))
        t=perf_counter()
        rank={v:i for i,v in enumerate(self.order)};last=list(range(n));ending=[[] for _ in range(n)]
        for vs,rows in tables:
            if not rows:
                self.root=-1;self.layers=tuple(() for _ in range(n));self.stats=dict(nodes=0,raw_states=0,build_seconds=perf_counter()-t);return
            if not vs:continue
            ix=tuple(rank[v] for v in vs);end=max(ix)
            for j in ix:last[j]=max(last[j],end)
            ending[end].append((ix,set(rows)))
        columns,rhs=column_form(n,eqs,self.order)
        suffix,dims,r=bases(columns)
        if not contains(suffix[0],rhs):
            self.root=-1;self.layers=tuple(() for _ in range(n));self.stats=dict(nodes=0,raw_states=0,rank=r,linear_inconsistent=True,build_seconds=perf_counter()-t);return
        states=[((),rhs)];front=();raw=[];profile=[1];bounds=[1];total=1;width=0
        for i in range(n):
            if perf_counter()-t>seconds:raise Budget('syndrome construction time')
            nxt=tuple(j for j in front+(i,) if last[j]>i)
            pos={j:k for k,j in enumerate(front+(i,))}
            checks=[(tuple(pos[j] for j in vs),rows) for vs,rows in ending[i]]
            keep=tuple(pos[j] for j in nxt);out=[];new=[];lookup={}
            for a,s in states:
                e=[]
                for x in (0,1):
                    z=a+(x,);res=s^(columns[i] if x else 0)
                    if contains(suffix[i+1],res) and all(tuple(z[k] for k in ix) in rows for ix,rows in checks):
                        state=(tuple(z[k] for k in keep),res)
                        if state not in lookup:lookup[state]=len(new);new.append(state)
                        e.append(lookup[state])
                    else:e.append(-1)
                out.append(tuple(e))
                if total+len(new)>cap:raise Budget('syndrome state cap')
            states=new;raw.append(out);front=nxt;total+=len(states);profile.append(len(states))
            bounds.append(1<<(len(nxt)+dims[i+1]));width=max(width,len(nxt))
            assert len(states)<=bounds[-1]
            if not tables:assert len(states)==1<<dims[i+1],(i,len(states),dims[i+1])
        # Reuse same exact bottom-up equivalence of continuations.
        classes=[0]*len(states);layers=[]
        for out in reversed(raw):
            cls=[];u={};nodes=[]
            for row in out:
                sig=tuple(-1 if c<0 else classes[c] for c in row)
                if all(c<0 for c in sig):cls.append(-1);continue
                if sig not in u:u[sig]=len(nodes);nodes.append(sig)
                cls.append(u[sig])
            classes=cls;layers.append(tuple(nodes))
        self.root=classes[0] if n else 0;self.layers=tuple(reversed(layers))
        if not tables:
            assert all(len(layer)==1<<d for layer,d in zip(self.layers,dims)),(dims,[len(x) for x in self.layers])
        self.stats=dict(rank=r,rank_cut_max=max(dims),table_width=width,raw_states=total,nodes=sum(map(len,self.layers))+(bool(states)),peak_raw=max(profile),peak_minimal=max(map(len,self.layers),default=0),max_certificate=max(bounds),build_seconds=perf_counter()-t)
