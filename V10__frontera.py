"""Layered frontier quotient (compiled exact relation, not a solution catalog).
A layer preserves its variable even when logically irrelevant: future unary evidence works.
"""
from time import perf_counter
from math import prod
from residual import Budget

class Frontier:
    def __init__(self,n,q,tables,order=None,cap=250000,seconds=15):
        self.n=n;self.q=q;self.order=tuple(range(n) if order is None else order)
        assert sorted(self.order)==list(range(n))
        rank={x:i for i,x in enumerate(self.order)}
        last=list(range(n));ending=[[] for _ in range(n)]
        impossible=False
        for vs,rows in tables:
            if not rows:impossible=True;continue
            if not vs:continue
            ix=tuple(rank[v] for v in vs)
            end=max(ix)
            for j in ix:last[j]=max(last[j],end)
            ending[end].append((ix,set(rows)))
        t=perf_counter();front=();states=[()];raw=[];total=1;max_raw=1;max_width=0
        if impossible:
            self.root=-1;self.layers=tuple(() for _ in range(n));self.stats=dict(raw_states=0,nodes=0,width=0,upper_bound=0,build_seconds=perf_counter()-t);return
        for i in range(n):
            if perf_counter()-t>seconds:raise Budget('frontier construction time')
            nxt=tuple(j for j in front+(i,) if last[j]>i)
            assert all(j<=i for j in nxt)
            ix={v:j for j,v in enumerate(front+(i,))}
            checks=[(tuple(ix[j] for j in vs),rows) for vs,rows in ending[i]]
            keep=tuple(ix[j] for j in nxt)
            out=[];new=[];lookup={}
            for s in states:
                edge=[]
                for x in range(q):
                    z=s+(x,)
                    if all(tuple(z[j] for j in inds) in rows for inds,rows in checks):
                        dest=tuple(z[j] for j in keep)
                        if dest not in lookup:lookup[dest]=len(new);new.append(dest)
                        edge.append(lookup[dest])
                    else:edge.append(-1)
                out.append(tuple(edge))
                if total+len(new)>cap:raise Budget('frontier state cap')
            raw.append(out);states=new;front=nxt;total+=len(states);max_raw=max(max_raw,len(states));max_width=max(max_width,len(nxt))
        # Minimize exactly by residual continuation equivalence for the fixed layered order.
        layers=[];classes=[0]*len(states)
        for out in reversed(raw):
            cls=[];unique={};nodes=[]
            for row in out:
                sig=tuple(-1 if k<0 else classes[k] for k in row)
                if all(x<0 for x in sig):cls.append(-1);continue
                if sig not in unique:unique[sig]=len(nodes);nodes.append(sig)
                cls.append(unique[sig])
            classes=cls;layers.append(tuple(nodes))
        self.root=classes[0] if n else 0
        self.layers=tuple(reversed(layers))
        self.stats=dict(raw_states=total,nodes=sum(map(len,self.layers))+(n==0 or bool(states)),width=max_width,peak_raw=max_raw,peak_minimal=max(map(len,self.layers),default=0),upper_bound=q**max_width,build_seconds=perf_counter()-t)
    def query(self,pins=None,count=False):
        """Pins use original coordinates. Fresh backward DP; no previous-answer cache."""
        if self.root<0:return 0,None
        pins=pins or {};assert all(0<=i<self.n and 0<=x<self.q for i,x in pins.items())
        vals=[None]*(self.n+1);vals[-1]=[1]
        rr=range(self.q)
        for i in range(self.n-1,-1,-1):
            allowed=(pins[self.order[i]],) if self.order[i] in pins else rr
            following=vals[i+1];layer=self.layers[i]
            if count:
                vals[i]=[sum(following[row[x]] for x in allowed if row[x]>=0) for row in layer]
            else:
                vals[i]=[int(any(row[x]>=0 and following[row[x]] for x in allowed)) for row in layer]
        c=vals[0][self.root]
        if not c:return 0,None
        w=[0]*self.n;node=self.root
        for i,layer in enumerate(self.layers):
            allowed=(pins[self.order[i]],) if self.order[i] in pins else rr
            row=layer[node];x=next(x for x in allowed if row[x]>=0 and vals[i+1][row[x]])
            w[self.order[i]]=x;node=row[x]
        return c,tuple(w)
