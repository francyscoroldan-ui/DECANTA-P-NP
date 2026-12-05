"""Exact binary pair energies: switching by GF(2), then min-cut/max-flow.
Optional small vertex-deletion backdoor; every branch has dual certificate.
"""
from collections import defaultdict,deque
from itertools import product
from time import perf_counter
import sys
sys.setrecursionlimit(max(20000,sys.getrecursionlimit()))
def merge(pairs):
    out={}
    for u,v,a in pairs:
        if u==v:raise ValueError('use unary for loops')
        if u>v:u,v=v,u;a=(a[0],a[2],a[1],a[3])
        key=u,v
        out[key]=tuple(x+y for x,y in zip(out.get(key,(0,0,0,0)),a))
    return tuple((u,v,a) for (u,v),a in out.items())
def delta(a):return a[1]+a[2]-a[0]-a[3]
def switching(n,pairs,deleted=0):
    g=[[] for i in range(n)]
    for u,v,a in pairs:
        if not delta(a) or deleted>>u&1 or deleted>>v&1:continue
        s=int(delta(a)<0);g[u].append((v,s));g[v].append((u,s))
    val=[None]*n;parent=[-1]*n
    for r in range(n):
        if val[r] is not None or deleted>>r&1:continue
        val[r]=0;q=deque((r,))
        while q:
            u=q.popleft()
            for v,s in g[u]:
                z=val[u]^s
                if val[v] is None:val[v]=z;parent[v]=u;q.append(v)
                elif val[v]!=z:
                    # Inconsistent tree paths plus (u,v) contain a signed odd cycle.
                    aa=[];x=u
                    while x!=-1:aa.append(x);x=parent[x]
                    bb=[];x=v
                    while x not in aa:bb.append(x);x=parent[x]
                    return None,tuple(aa[:aa.index(x)+1]+bb)
    return tuple(0 if x is None else x for x in val),None
def find_cut(n,pairs,k):
    # Exact search bounded by k; branch over certified inconsistent cycle.
    def go(B,left):
        z,cycle=switching(n,pairs,B)
        if cycle is None:return B
        if not left:return None
        degree=defaultdict(int)
        for u,v,a in pairs:
            if delta(a):degree[u]+=1;degree[v]+=1
        for v in sorted(cycle,key=lambda x:(-degree[x],x)):
            C=go(B|(1<<v),left-1)
            if C is not None:return C
        return None
    for j in range(k+1):
        B=go(0,j)
        if B is not None:return B
    return None
class Flow:
    def __init__(self,n):self.g=[[] for _ in range(n)];self.edges=[]
    def edge(self,u,v,c):
        if c<0:raise ValueError('capacity')
        a=[v,c,len(self.g[v])];b=[u,0,len(self.g[u])]
        self.g[u].append(a);self.g[v].append(b);self.edges.append((u,v,c,a))
    def solve(self,s,t):
        n=len(self.g);value=0;inf=sum(c for u,v,c,a in self.edges)+1
        while True:
            lev=[-1]*n;lev[s]=0;q=deque((s,))
            while q:
                u=q.popleft()
                for v,c,r in self.g[u]:
                    if c and lev[v]<0:lev[v]=lev[u]+1;q.append(v)
            if lev[t]<0:break
            it=[0]*n
            def dfs(u,f):
                if u==t:return f
                while it[u]<len(self.g[u]):
                    a=self.g[u][it[u]];v,c,r=a
                    if c and lev[v]==lev[u]+1:
                        z=dfs(v,min(f,c))
                        if z:a[1]-=z;self.g[v][r][1]+=z;return z
                    it[u]+=1
                return 0
            while True:
                z=dfs(s,inf)
                if not z:break
                value+=z
        S={i for i,x in enumerate(lev) if x>=0}
        # Independent primal/dual equality check of stored flow and cut.
        bal=[0]*n;cut=0
        for u,v,c,a in self.edges:
            f=c-a[1];assert 0<=f<=c
            bal[u]-=f;bal[v]+=f
            if u in S and v not in S:cut+=c
        assert cut==value and bal[s]==-value and bal[t]==value and all(not x for i,x in enumerate(bal) if i not in (s,t))
        return value,S,dict(edges=len(self.edges),cut=cut,flow=value)
def eval_energy(unary,pairs,x):
    return sum(a[x[i]] for i,a in enumerate(unary))+sum(a[2*x[u]+x[v]] for u,v,a in pairs)
def cut_solve(unary,pairs):
    n=len(unary);s=n;t=n+1;g=Flow(n+2);off=0;linear=[0]*n
    for i,(a,b) in enumerate(unary):off+=a;linear[i]+=b-a
    for u,v,a in pairs:
        w=delta(a);assert w>=0
        off+=a[0];linear[u]+=a[3]-a[1];linear[v]+=a[1]-a[0]
        if w:g.edge(u,v,w)
    for i,c in enumerate(linear):
        if c>=0:g.edge(i,t,c)
        else:g.edge(s,i,-c);off+=c
    value,S,cert=g.solve(s,t);x=tuple(int(i in S) for i in range(n));val=value+off
    assert eval_energy(unary,pairs,x)==val
    return val,x,cert
def transform(unary,pairs,s):
    return tuple((a[s[i]],a[1^s[i]]) for i,a in enumerate(unary)),tuple((u,v,tuple(a[2*(x^s[u])+(y^s[v])] for x,y in product((0,1),repeat=2))) for u,v,a in pairs)
def condition(unary,pairs,pins):
    # Keep n slots for decoding; fixed slots become energy-neutral, add constant.
    un=[list(a) for a in unary];off=0;ps=[]
    for i,b in pins.items():off+=un[i][b];un[i]=[0,0]
    for u,v,a in pairs:
        if u in pins and v in pins:off+=a[2*pins[u]+pins[v]]
        elif u in pins:
            for b in (0,1):un[v][b]+=a[2*pins[u]+b]
        elif v in pins:
            for b in (0,1):un[u][b]+=a[2*b+pins[v]]
        else:ps.append((u,v,a))
    return tuple(map(tuple,un)),tuple(ps),off
def solve(unary,pairs,k=2):
    t=perf_counter();n=len(unary);pairs=merge(pairs);B=find_cut(n,pairs,k)
    if B is None:return None,None,dict(status='unknown',seconds=perf_counter()-t)
    vs=[v for v in range(n) if B>>v&1];bounds=[];best=None;witness=None
    for bits in product((0,1),repeat=len(vs)):
        pins=dict(zip(vs,bits));u,p,off=condition(unary,pairs,pins);s,cycle=switching(n,p);assert cycle is None
        uu,pp=transform(u,p,s);z,w,cert=cut_solve(uu,pp);z+=off
        w=tuple(pins.get(i,b^s[i]) for i,b in enumerate(w));assert z==eval_energy(unary,pairs,w)
        bounds.append(dict(value=z,**cert))
        if best is None or z<best:best=z;witness=w
    return best,witness,dict(status='ok',cut_size=len(vs),branches=len(bounds),certificates=bounds,seconds=perf_counter()-t)
