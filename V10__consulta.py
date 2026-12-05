"""Prepared viability transitions. No catalog of assignments or previous queries."""
from polinomios import Budget
from time import perf_counter
class Prepared:
    def __init__(self,q,entries_cap=2000000,width_cap=10):
        self.q=q;self.tables=[];cache={};used=0;t=perf_counter()
        if q.root<0:
            self.stats=dict(entries=0,unique=0,seconds=0);return
        for i,layer in enumerate(q.layers):
            w=len(q.layers[i+1]) if i+1<q.n else 1
            if w>width_cap:raise Budget('prepared width')
            k=(layer,w)
            if k not in cache:
                m=1<<w;used+=3*m
                if used>entries_cap:raise Budget('prepared transfer entries')
                a=[];b=[]
                for state in range(m):
                    t0=t1=0
                    for j,(x,y) in enumerate(layer):
                        if x>=0 and state>>x&1:t0|=1<<j
                        if y>=0 and state>>y&1:t1|=1<<j
                    a.append(t0);b.append(t1)
                cache[k]=(tuple(a),tuple(b),tuple(x|y for x,y in zip(a,b)))
            self.tables.append(cache[k])
        self.stats=dict(entries=used,unique=len(cache),seconds=perf_counter()-t)
    def query(self,pins=None):
        q=self.q
        if q.root<0:return 0,None
        pins=pins or {};masks=[0]*(q.n+1);masks[-1]=1
        order=q.order
        for i in range(q.n-1,-1,-1):masks[i]=self.tables[i][pins.get(order[i],2)][masks[i+1]]
        if not (masks[0]>>q.root&1):return 0,None
        out=[0]*q.n;u=q.root
        for i,layer in enumerate(q.layers):
            x,y=layer[u];v=order[i];p=pins.get(v,2)
            if p!=1 and x>=0 and masks[i+1]>>x&1:u=x
            else:
                assert p!=0 and y>=0 and masks[i+1]>>y&1
                out[v]=1;u=y
        return 1,tuple(out)
