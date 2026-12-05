"""Segundo motor común: olvidar información que ya no cambia el futuro.
Programación dinámica sobre la frontera de las restricciones (orden fijo).
Implementación experimental; no es una técnica inédita.
"""
from decanta import *
from collections import deque
from time import perf_counter

def domains_gac(n,q,cs):
    """Poda genérica por soporte local, preserva todas las soluciones."""
    dom=[(1<<q)-1]*n;inc=[[] for _ in range(n)]
    for j,c in enumerate(cs):
        for i in c.vs:inc[i].append(j)
    queue=deque(range(len(cs)));pending=set(queue)
    while queue:
        ci=queue.popleft();pending.remove(ci);c=cs[ci]
        sup=[0]*len(c.vs)
        for a in c.allowed:
            if all(dom[i]&(1<<v) for i,v in zip(c.vs,a)):
                for j,v in enumerate(a):sup[j]|=1<<v
        for i,s in zip(c.vs,sup):
            if not s:return None
            if s!=dom[i]:
                dom[i]=s
                for j in inc[i]:
                    if j not in pending:pending.add(j);queue.append(j)
    return [[v for v in range(q) if mask&(1<<v)] for mask in dom]

def frontier(n,q,cs,order=None,cap_states=100000,cap_transitions=2000000):
    t=perf_counter();order=tuple(range(n)) if order is None else tuple(order)
    rank={v:i for i,v in enumerate(order)};last=[-1]*n;inc=[[] for _ in range(n)]
    for c in cs:
        e=max(rank[i] for i in c.vs)
        for i in c.vs:last[i]=max(last[i],e);inc[i].append(c)
    domains=domains_gac(n,q,cs)
    width=max(sum(last[v]>k for v in order[:k+1]) for k in range(n)) if n else 0
    if domains is None:return {'status':'ok','count':0,'witness':None,'width':width,'peak':0,'transitions':0,'ms':(perf_counter()-t)*1000}
    old=[];states={(): (1,())};peak=1;transitions=0
    for k,v in enumerate(order):
        pi={x:i for i,x in enumerate(old)}
        new=[x for x in old+[v] if last[x]>k]
        indices=[pi[x] if x!=v else -1 for x in new]
        tests=[]
        for c in inc[v]:
            selected=[j for j,i in enumerate(c.vs) if rank[i]<=k]
            inds=tuple(-1 if c.vs[j]==v else pi[c.vs[j]] for j in selected)
            allowed={tuple(a[j] for j in selected) for a in c.allowed}
            tests.append((inds,allowed))
        nxt={}
        for state,(count,witness) in states.items():
            for value in domains[v]:
                transitions+=1
                if transitions>cap_transitions:
                    return {'status':'budget','reason':'transitions','width':width,'peak':peak,'transitions':transitions,'ms':(perf_counter()-t)*1000}
                if not all(tuple(value if i==-1 else state[i] for i in inds) in allow for inds,allow in tests):continue
                key=tuple(value if i==-1 else state[i] for i in indices)
                if key in nxt:nxt[key]=(nxt[key][0]+count,nxt[key][1])
                else:
                    nxt[key]=(count,witness+(value,))
                    if len(nxt)>cap_states:
                        return {'status':'budget','reason':'states','width':width,'peak':len(nxt),'transitions':transitions,'ms':(perf_counter()-t)*1000}
        states=nxt;old=new;peak=max(peak,len(states))
        if not states:break
    if not states:cnt=0;sol=None
    else:
        assert len(states)==1 and not old
        cnt,w=states[()];sol=[0]*n
        for i,v in enumerate(order):sol[v]=w[i]
        assert verify(sol,cs,n,q)
    return {'status':'ok','count':cnt,'witness':sol,'width':width,'peak':peak,'transitions':transitions,'ms':(perf_counter()-t)*1000}
