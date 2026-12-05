"""DECANTA v2: exact finite CSP, shared knowledge, matching, propagation and
adaptive factoring. Count is capped at limit; Budget is never treated as UNSAT."""
from decanta import Constraint, verify, Budget
from cierre import infer_cliques
from collections import deque
from itertools import combinations
from time import perf_counter

def values(b):
    while b:
        t=b&-b; b^=t
        yield t.bit_length()-1

def matching(masks,q):
    """Supported edges of a square bipartite graph, via perfect matching
    and alternating cycles. No enumeration of permutations."""
    if len(masks)!=q:raise ValueError('square matching required')
    owner=[-1]*q
    def augment(i,seen):
        for v in values(masks[i]):
            if v in seen:continue
            seen.add(v)
            if owner[v]<0 or augment(owner[v],seen):
                owner[v]=i;return True
        return False
    for i in sorted(range(q),key=lambda i:masks[i].bit_count()):
        if not augment(i,set()):return None
    reach=[sum(1<<owner[v] for v in values(m)) for m in masks]
    for k in range(q):
        for i in range(q):
            if reach[i]&(1<<k):reach[i]|=reach[k]
    return tuple(sum(1<<v for v in values(m) if reach[owner[v]]&(1<<i)) for i,m in enumerate(masks))

class Table:
    def __init__(self,q,allowed,k):
        # Linear-sized byte buffers avoid progressively copying gigantic
        # Python integers for each individual allowed tuple.
        if len(allowed)>512:
            buffers=[[bytearray((len(allowed)+7)//8) for _ in range(q)] for _ in range(k)]
            for r,a in enumerate(allowed):
                pos=r>>3;mask=1<<(r&7)
                for j,v in enumerate(a):buffers[j][v][pos]|=mask
            self.bits=[[int.from_bytes(b,'little') for b in row] for row in buffers]
        else:
            self.bits=[[0]*q for _ in range(k)]
            for r,a in enumerate(allowed):
                for j,v in enumerate(a):self.bits[j][v]|=1<<r
        self.allowed=allowed
        self.full=(1<<len(allowed))-1
        self.cache={}
    def live(self,masks):
        live=self.full
        for m,rows in zip(masks,self.bits):
            union=0
            for v in values(m):union|=rows[v]
            live&=union
            if not live:break
        return live
    def support(self,masks):
        if masks in self.cache:return self.cache[masks],True
        live=self.live(masks)
        sup=tuple(sum(1<<v for v in values(m) if rows[v]&live) for m,rows in zip(masks,self.bits)) if live else None
        if len(self.cache)<8192:self.cache[masks]=sup
        return sup,False

class Knowledge:
    def __init__(self):
        self.tables={};self.matches={};self.components={}
    def table(self,q,c):
        key=(q,len(c.vs),c.allowed)
        if key not in self.tables:self.tables[key]=Table(q,c.allowed,len(c.vs))
        return self.tables[key]
    def match(self,q,masks):
        order=sorted(range(q),key=masks.__getitem__)
        key=(q,tuple(masks[i] for i in order))
        hit=key in self.matches
        if hit:sup=self.matches[key]
        else:
            sup=matching(key[1],q)
            if len(self.matches)<100000:self.matches[key]=sup
        if sup is None:return None,hit
        out=[0]*q
        for i,v in zip(order,sup):out[i]=v
        return tuple(out),hit

def solve(n,q,cs,limit=2,knowledge=None,seconds=2,nodes_cap=200000, factor=True, strategy="adaptive"):
    assert limit>=1
    K=knowledge if knowledge is not None else Knowledge()
    t=perf_counter(); deadline=t+seconds
    stats=dict(nodes=0,branches=0,propagations=0,cache_hits=0,components=0,component_hits=0,root_fixed=0,cliques=0,match_checks=0,relation_branches=0)
    def result(status,count=None,w=None):
        return dict(status=status,count=count,witness=w,ms=(perf_counter()-t)*1000,**stats)
    cliques,capped,_=infer_cliques(n,q,cs)
    if any(len(c)>q for c in cliques):return result('exact',0)
    stats['cliques']=len(cliques)
    covered={p for c in cliques for p in combinations(c,2)}
    rules=[];adj=[set() for _ in range(n)];inc=[[] for _ in range(n)]
    for c in cs:
        if len(c.vs)==2 and tuple(sorted(c.vs)) in covered and len(c.allowed)==q*(q-1) and all(a!=b for a,b in c.allowed):continue
        rules.append((c.vs,K.table(q,c),c.allowed))
    rules.extend((c,None,None) for c in cliques)
    for j,(vs,_,_) in enumerate(rules):
        for i in vs:
            inc[i].append(j);adj[i].update(x for x in vs if x!=i)
    weights=[1]*len(rules)
    long_rules=[r for r,(vs,tab,_) in enumerate(rules) if tab is not None and len(vs)>=7]
    if strategy=="adaptive":strategy="relation" if long_rules else "variable"
    def checkbudget():
        if stats['nodes']>nodes_cap or perf_counter()>deadline:raise Budget('resource limit')
    def propagate(dom,queue):
        queue=deque(queue);pending=set(queue)
        while queue:
            j=queue.popleft();pending.remove(j)
            vs,tab,_=rules[j];m=tuple(dom[i] for i in vs)
            stats['propagations']+=1
            if stats['propagations']%256==0:checkbudget()
            if tab is None:
                stats['match_checks']+=1
                sup,hit=K.match(q,m)
            else:sup,hit=tab.support(m)
            stats['cache_hits']+=hit
            if sup is None:
                weights[j]+=1;return False
            for i,s in zip(vs,sup):
                if dom[i]!=s:
                    dom[i]=s
                    for k in inc[i]:
                        if k not in pending:queue.append(k);pending.add(k)
        return True
    def split(active):
        left=set(active);comps=[]
        while left:
            i=left.pop();todo=[i];comp=[i]
            while todo:
                j=todo.pop();new=adj[j]&left;left.difference_update(new)
                todo.extend(new);comp.extend(new)
            comps.append(tuple(sorted(comp)))
        return comps
    def component_key(dom,active,cap):
        # Only compile small active components. Encode every overlapping rule,
        # including projected constraints' current fixed boundaries. No hashing
        # approximation or assumption of general graph isomorphism.
        if len(active)>9:return None
        index={v:i for i,v in enumerate(active)};rids={r for v in active for r in inc[v]};descs=[]
        for r in rids:
            vs,tab,allowed=rules[r]
            if tab is None:
                ids=tuple(sorted(index[v] for v in vs if v in index))
                # Fixed outsiders already eliminated by matching, but encode their masks.
                boundary=tuple(sorted(dom[v] for v in vs if v not in index))
                descs.append((0,ids,boundary))
            else:
                if len(allowed)>512:return None
                iv=[j for j,v in enumerate(vs) if v in index]
                seq=tuple(index[vs[j]] for j in iv)
                tuples=tuple(sorted(set(tuple(a[j] for j in iv) for a in allowed if all(dom[v]&(1<<x) for v,x in zip(vs,a)))))
                descs.append((1,seq,tuples))
        return (q,cap,tuple(dom[v] for v in active),tuple(sorted(set(descs))))
    def search(dom,scope,cap,queue):
        stats['nodes']+=1;checkbudget()
        if not propagate(dom,queue):return 0,None
        if stats['nodes']==1:stats['root_fixed']=sum(m.bit_count()==1 for m in dom)
        fixed={i:dom[i].bit_length()-1 for i in scope if dom[i].bit_count()==1}
        active=tuple(i for i in scope if i not in fixed)
        if not active:return 1,fixed
        key=component_key(dom,active,cap) if factor else None
        if key is not None and key in K.components:
            stats['component_hits']+=1
            count,seq=K.components[key]
            if not count:return 0,None
            return count,{**fixed,**dict(zip(active,seq))}
        comps=split(active) if factor else [active]
        if len(comps)>1:
            stats['components']+=len(comps)
            count=1;w=dict(fixed)
            for comp in comps:
                c,a=search(dom.copy(),comp,cap,())
                if c==0:
                    count=0;w=None;break
                count=min(cap,count*c);w.update(a)
        else:
            if strategy in ('weighted','relation'):
                i=min(active,key=lambda v:(dom[v].bit_count()/max(1,sum(weights[j] for j in inc[v] if sum(dom[x].bit_count()>1 for x in rules[j][0])>1)),dom[v].bit_count(),v))
            else:
                i=min(active,key=lambda v:(dom[v].bit_count(),-sum(dom[j].bit_count()>1 for j in adj[v]),-len(inc[v]),v))
            alternatives=[((i,v),) for v in values(dom[i])]
            if strategy=='relation':
                # Alternate between branching on individual values and on a
                # small number of whole compatible tuples of a long rule.
                active_set=set(active);best=None
                for r in long_rules:
                    vs,tab,_=rules[r]
                    k=sum(v in active_set for v in vs)
                    if k<3:continue
                    live=tab.live(tuple(dom[v] for v in vs));c=live.bit_count()
                    if not 2<=c<=8:continue
                    score=(c**(1/k),-k,-weights[r],r)
                    if best is None or score<best[0]:best=(score,r,live)
                if best:
                    _,r,live=best;vs,tab,_=rules[r]
                    alternatives=[tuple((v,x) for v,x in zip(vs,tab.allowed[j]) if v in active_set) for j in values(live)]
                    stats['relation_branches']+=1
            count=0;w=None
            for assignment in alternatives:
                stats['branches']+=1
                copy=dom.copy();queue=set()
                for v,x in assignment:
                    copy[v]=1<<x;queue.update(inc[v])
                c,a=search(copy,scope,cap-count,queue)
                if c:
                    if w is None:w=a
                    count+=c
                    if count>=cap:break
        if key is not None and len(K.components)<50000:
            K.components[key]=(count,None if w is None else tuple(w[i] for i in active))
        return count,w
    try:
        count,w=search([(1<<q)-1]*n,tuple(range(n)),limit,range(len(rules)))
        a=[w[i] for i in range(n)] if w is not None else None
        assert count==0 or verify(a,cs,n,q)
        return result('exact' if count<limit else 'capped',count,a)
    except Budget:return result('budget')
