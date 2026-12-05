"""Motor común de satisfacción de restricciones mediante DAG de decisiones reducido.
Dominio 0..q-1, variables 0..n-1, cada restricción una relación local.
No promete complejidad polinómica; límite de recursos explícito.
"""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from collections import deque
from time import perf_counter
import math

@dataclass(frozen=True)
class Constraint:
    vs: tuple
    allowed: tuple
    def check(self,a): return tuple(a[i] for i in self.vs) in self.allowed

def rule(vs,q,predicate):
    vs=tuple(vs)
    assert len(set(vs))==len(vs)
    return Constraint(vs,tuple(a for a in product(range(q),repeat=len(vs)) if predicate(a)))
def neq(i,j,q):return rule((i,j),q,lambda a:a[0]!=a[1])
def eq(i,j,q):return rule((i,j),q,lambda a:a[0]==a[1])
def fixed(i,v,q):return rule((i,),q,lambda a:a[0]==v)
def clause(vs,signs):return rule(vs,2,lambda a:any(x==s for x,s in zip(a,signs)))
def one(vs):return rule(vs,2,lambda a:sum(a)==1)
def verify(a,cs,n,q):
    return a is not None and len(a)==n and all(0<=v<q for v in a) and all(c.check(a) for c in cs)

class Budget(Exception):pass

def graph_order(n,cs):
    """Min-frontier heuristic. A connected component is processed together."""
    adj=[set() for _ in range(n)]
    for c in cs:
        for v in c.vs:adj[v].update(set(c.vs)-{v})
    remaining=set(range(n)); placed=set(); order=[]
    while remaining:
        # prefer neighbors of already placed; within that choose vertices which close frontiers.
        frontier={i for i in remaining if adj[i]&placed}
        choices=frontier or remaining
        def score(v):
            after=remaining-{v}
            opened=sum(bool(adj[x]&after) for x in placed|{v})
            return (opened,-len(adj[v]&placed),len(adj[v]&remaining),v)
        v=min(choices,key=score)
        placed.add(v);remaining.remove(v);order.append(v)
    return tuple(order)

class MDD:
    """DAG ordenado y reducido; nodos 0=imposible, 1=todo válido.
    Se reutilizan nodos y resultados de intersección; no hay ramificación en
    un árbol de asignaciones durante el paso de extracción de una respuesta.
    Conjuntar DAGs sí puede ser exponencial.
    """
    def __init__(self,n,q,order=None,cap=300000,apply_cap=2000000):
        self.n=n;self.q=q;self.order=tuple(range(n)) if order is None else tuple(order)
        assert sorted(self.order)==list(range(n))
        self.rank={v:i for i,v in enumerate(self.order)}
        self.nodes=[(n,()),(n,())];self.unique={};self.cache={};self.atoms={}
        self.cap=cap;self.apply_cap=apply_cap;self.calls=0;self.cache_hits=0
    def node(self,k,children):
        if len(set(children))==1:return children[0]
        key=(k,tuple(children))
        if key not in self.unique:
            if len(self.nodes)>=self.cap:raise Budget('nodos')
            self.unique[key]=len(self.nodes);self.nodes.append(key)
        return self.unique[key]
    def atom(self,c):
        if c in self.atoms:return self.atoms[c]
        indices=sorted(range(len(c.vs)),key=lambda i:self.rank[c.vs[i]])
        levels=[self.rank[c.vs[i]] for i in indices]
        allowed={tuple(a[i] for i in indices) for a in c.allowed}
        def make(k,p):
            if k==len(levels):return int(p in allowed)
            return self.node(levels[k],[make(k+1,p+(v,)) for v in range(self.q)])
        a=make(0,());self.atoms[c]=a;return a
    def meet(self,a,b):
        self.calls+=1
        if self.calls>self.apply_cap:raise Budget('intersecciones')
        if a==0 or b==0:return 0
        if a==1:return b
        if b==1 or a==b:return a
        key=(min(a,b),max(a,b))
        if key in self.cache:self.cache_hits+=1;return self.cache[key]
        ka,ca=self.nodes[a];kb,cb=self.nodes[b];k=min(ka,kb)
        children=[self.meet(ca[v] if ka==k else a,cb[v] if kb==k else b) for v in range(self.q)]
        r=self.node(k,children);self.cache[key]=r;return r
    def compile(self,cs,root=1):
        for c in cs:
            root=self.meet(root,self.atom(c))
            if root==0:break
        return root
    def witness(self,root):
        if root==0:return None
        a=[0]*self.n
        while root>1:
            k,children=self.nodes[root]
            v=next(i for i,c in enumerate(children) if c!=0)
            a[self.order[k]]=v;root=children[v]
        return a
    def count(self,root):
        @lru_cache(None)
        def inner(u,level):
            if u==0:return 0
            if u==1:return self.q**(self.n-level)
            k,children=self.nodes[u]
            return self.q**(k-level)*sum(inner(c,k+1) for c in children)
        return inner(root,0)
    def reachable(self,root):
        seen=set();todo=[root]
        while todo:
            u=todo.pop()
            if u in seen:continue
            seen.add(u)
            if u>1:todo.extend(self.nodes[u][1])
        return len(seen)
    def reset_budget(self):self.calls=0;self.cache_hits=0

def reference(n,q,cs,limit=2,cap=150000):
    """Solucionador independiente: propagación por tablas y DFS, cuenta hasta limit.
    No usa DAG ni caché de conocimiento. Retorna lista hasta el límite."""
    full=(1<<q)-1;inc=[[] for _ in range(n)]
    for j,c in enumerate(cs):
        for i in c.vs:inc[i].append(j)
    sols=[];nodes=0
    def propagate(dom,queue):
        queue=deque(queue);in_queue=set(queue)
        while queue:
            ci=queue.popleft();in_queue.remove(ci);c=cs[ci]
            support=[0]*len(c.vs)
            for a in c.allowed:
                if all(dom[i]&(1<<v) for i,v in zip(c.vs,a)):
                    for j,v in enumerate(a):support[j]|=1<<v
            for i,s in zip(c.vs,support):
                if not s:return False
                if dom[i]!=s:
                    dom[i]=s
                    for j in inc[i]:
                        if j not in in_queue:queue.append(j);in_queue.add(j)
        return True
    def dfs(dom,queue):
        nonlocal nodes
        nodes+=1
        if nodes>cap:raise Budget('reference')
        if not propagate(dom,queue):return
        rest=[i for i in range(n) if dom[i].bit_count()>1]
        if not rest:sols.append([b.bit_length()-1 for b in dom]);return
        i=min(rest,key=lambda i:(dom[i].bit_count(),-len(inc[i]),i));bits=dom[i]
        while bits and len(sols)<limit:
            b=bits&-bits;bits^=b;copy=dom.copy();copy[i]=b;dfs(copy,inc[i])
    dfs([full]*n,range(len(cs)))
    return sols,nodes
