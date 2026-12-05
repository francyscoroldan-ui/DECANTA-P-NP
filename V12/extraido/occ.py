"""Exact signed vertex deletion via OCT iterative compression (corrected Gemini route).
No claim of fastest known OCT. Terminal vertices in the separator are deletable.
"""
from collections import deque
from itertools import product
from v11 import energia as en

def color(adj,active):
    c={}
    for u in active:
        if u in c:continue
        c[u]=0;q=deque([u])
        while q:
            v=q.popleft()
            for w in adj[v]&active:
                if w not in c:c[w]=1^c[v];q.append(w)
                elif c[w]==c[v]:return None
    return c

def separator(adj,R,S,T,k):
    # terminals also have unit vertex capacity, including S intersection T.
    if not S or not T:return set()
    ids={v:i for i,v in enumerate(sorted(R))};n=len(ids);src=2*n;snk=src+1;g=[{} for _ in range(2*n+2)];inf=k+1
    def edge(u,v,c):g[u][v]=g[u].get(v,0)+c;g[v].setdefault(u,0)
    for v,i in ids.items():
        edge(2*i,2*i+1,1)
        if v in S:edge(src,2*i,inf)
        if v in T:edge(2*i+1,snk,inf)
        for w in adj[v]&R:edge(2*i+1,2*ids[w],inf)
    flow=0
    while True:
        par={src:-1};q=deque([src])
        while q and snk not in par:
            u=q.popleft()
            for v,c in g[u].items():
                if c and v not in par:par[v]=u;q.append(v)
        if snk not in par:break
        v=snk;f=inf
        while v!=src:u=par[v];f=min(f,g[u][v]);v=u
        flow+=f
        if flow>k:return None
        v=snk
        while v!=src:u=par[v];g[u][v]-=f;g[v][u]+=f;v=u
    cut={v for v,i in ids.items() if 2*i in par and 2*i+1 not in par};assert len(cut)==flow
    return cut

def compress(adj,A,W,k,stats):
    R=A-W;c=color(adj,R);assert c is not None
    vs=sorted(W)
    for vals in product((-1,0,1),repeat=len(vs)):
        stats['partitions']+=1;D={v for v,x in zip(vs,vals) if x<0};left=k-len(D)
        if left<0:continue
        fixed={v:x for v,x in zip(vs,vals) if x>=0}
        if any(fixed[v]==fixed[w] for v in fixed for w in adj[v]&fixed.keys()):continue
        S=set();T=set()
        for v,x in fixed.items():
            for w in adj[v]&R:
                (S if (x^1^c[w])==0 else T).add(w)
        stats['flows']+=1;C=separator(adj,R,S,T,left)
        if C is not None:
            B=D|C;assert len(B)<=k and color(adj,A-B) is not None;return B
    return None

def signed_cut(n,edges,k):
    adj=[set() for _ in range(n)];aux={}
    for u,v,s in edges:
        if u==v or not 0<=u<n or not 0<=v<n or s not in (0,1):raise ValueError('edge')
        if s:adj[u].add(v);adj[v].add(u)
        else:
            w=len(adj);adj.append({u,v});adj[u].add(w);adj[v].add(w);aux[w]=u
    A=set();W=set();stats={'partitions':0,'flows':0,'compressions':0}
    for v in range(len(adj)):
        A.add(v)
        if color(adj,A-W) is not None:continue
        W.add(v)
        if len(W)>k:
            stats['compressions']+=1;W=compress(adj,A,W,k,stats)
            if W is None:return None,stats
    B={aux.get(v,v) for v in W}
    assert color(adj,A-B) is not None and len(B)<=k
    return B,stats

def solve_energy(unary,pairs,k=2):
    """FPT recognition + all 2^|B| assignments + exact V11 mincuts."""
    pairs=en.merge(pairs);n=len(unary);edges=[(u,v,int(en.delta(a)<0)) for u,v,a in pairs if en.delta(a)]
    B,stats=signed_cut(n,edges,k)
    if B is None:return None,None,dict(status='unknown',**stats)
    best=None;wit=None;certs=[];vs=sorted(B)
    for bits in product((0,1),repeat=len(vs)):
        pins=dict(zip(vs,bits));u,p,off=en.condition(unary,pairs,pins);s,cycle=en.switching(n,p);assert cycle is None
        uu,pp=en.transform(u,p,s);z,w,cert=en.cut_solve(uu,pp);z+=off
        w=tuple(pins.get(i,b^s[i]) for i,b in enumerate(w));assert en.eval_energy(unary,pairs,w)==z
        certs.append(dict(pins=pins,value=z,**cert))
        if best is None or z<best:best=z;wit=w
    return best,wit,dict(status='ok',cut=vs,branches=len(certs),certificates=certs,**stats)
