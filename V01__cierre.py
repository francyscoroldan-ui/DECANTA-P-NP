"""Tercer motor: descubrir restricciones implícitas en la estructura.
Extrae cliques del grafo de desigualdades; una clique requiere valores distintos.
Propaga soporte de las relaciones locales y de sus cliques sin adivinar.
"""
from decanta import *
from functools import lru_cache
from collections import deque
from time import perf_counter

def infer_cliques(n,q,cs,cap=10000):
    adj=[set() for _ in range(n)]
    for c in cs:
        if len(c.vs)==2 and len(c.allowed)==q*(q-1) and all(a!=b for a,b in c.allowed):
            i,j=c.vs;adj[i].add(j);adj[j].add(i)
    cliques=[];visited=0;exhausted=False
    def bk(r,p,x):
        nonlocal visited,exhausted
        if exhausted:return
        visited+=1
        if visited>cap:exhausted=True;return
        if len(r)+len(p)<q:return
        if not p and not x:
            if len(r)>=q:cliques.append(tuple(sorted(r)))
            return
        pivot=max(p|x,key=lambda i:len(p&adj[i]),default=None)
        for v in sorted(p-(adj[pivot] if pivot is not None else set())):
            bk(r|{v},p&adj[v],x&adj[v]);p.remove(v);x.add(v)
    bk(set(),set(range(n)),set())
    return cliques,exhausted,visited

def alldiff_support(masks,q):
    if len(masks)>q:return None
    @lru_cache(None)
    def feasible(i,used):
        if i==len(masks):return True
        bits=masks[i]&~used
        while bits:
            b=bits&-bits;bits^=b
            if feasible(i+1,used|b):return True
        return False
    if not feasible(0,0):return None
    supported=[0]*len(masks);visited=set()
    def walk(i,used):
        if i==len(masks) or (i,used) in visited:return
        visited.add((i,used));bits=masks[i]&~used
        while bits:
            b=bits&-bits;bits^=b
            if feasible(i+1,used|b):
                supported[i]|=b;walk(i+1,used|b)
    walk(0,0);return supported

def closure(n,q,cs):
    t=perf_counter();cliques,capped,visits=infer_cliques(n,q,cs)
    dom=[(1<<q)-1]*n;rules=[(c.vs,c.allowed) for c in cs]+[(c,None) for c in cliques]
    inc=[[] for _ in range(n)]
    for j,(vs,_) in enumerate(rules):
        for i in vs:inc[i].append(j)
    queue=deque(range(len(rules)));pending=set(queue);updates=checks=0
    def ret(status,w=None):
        return {'status':status,'witness':w,'domains':dom,'cliques':len(cliques),'clique_capped':capped,
                'checks':checks,'updates':updates,'fixed':sum(d.bit_count()==1 for d in dom),'ms':(perf_counter()-t)*1000}
    while queue:
        ci=queue.popleft();pending.remove(ci);vs,allowed=rules[ci];checks+=1
        if allowed is None:
            sup=alldiff_support([dom[i] for i in vs],q)
            if sup is None:return ret('inconsistent')
        else:
            sup=[0]*len(vs)
            for a in allowed:
                if all(dom[i]&(1<<v) for i,v in zip(vs,a)):
                    for j,v in enumerate(a):sup[j]|=1<<v
        for i,s in zip(vs,sup):
            if not s:return ret('inconsistent')
            if s!=dom[i]:
                dom[i]=s;updates+=1
                for j in inc[i]:
                    if j not in pending:pending.add(j);queue.append(j)
    if all(d.bit_count()==1 for d in dom):
        w=[d.bit_length()-1 for d in dom]
        assert verify(w,cs,n,q)
        return ret('solved',w)
    return ret('stalled')

def restrict(cs,domains,q):
    return [Constraint((i,),tuple((v,) for v in range(q) if d&(1<<v))) for i,d in enumerate(domains) if d!=(1<<q)-1]+cs
