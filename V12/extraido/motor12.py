"""V12: parity quotient, independent components, renamed Horn, join forest, bounded branches.
Inputs explicit Boolean relations with V11 bitmask rows. Count and decision are distinct.
No universal tractability claim. UNKNOWN is never UNSAT. Standard library.
"""
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter
from v11 import estructura as e
from r01 import arbol

class Parity:
    def __init__(self,n): self.p=list(range(n)); self.w=[0]*n; self.sz=[1]*n
    def find(self,a):
        if self.p[a]!=a:
            p=self.p[a]; r,b=self.find(p); self.w[a]^=b; self.p[a]=r
        return self.p[a],self.w[a]
    def union(self,a,b,c):
        r,x=self.find(a); s,y=self.find(b)
        if r==s:return (x^y)==c
        if self.sz[r]<self.sz[s]:r,s=s,r
        self.p[s]=r;self.w[s]=x^y^c;self.sz[r]+=self.sz[s];return True

def merge_tables(cs):
    out={}
    for vs,rr in cs:
        order=sorted(range(len(vs)),key=lambda j:vs[j]);scope=tuple(vs[j] for j in order)
        rows={sum((r>>j&1)<<i for i,j in enumerate(order)) for r in rr}
        if scope in out:out[scope]&=rows
        else:out[scope]=rows
    return tuple((s,tuple(sorted(r))) for s,r in sorted(out.items()) if len(r)!=1<<len(s))

def quotient(n,cs):
    """Extract every local constant and pair-parity identity, substitute simultaneously.
    Each pass strictly decreases the variable count or stops. Map is bijective on solutions.
    Original variable i = (new variable map[i][0] or zero if -1) XOR offset.
    """
    origin=[(i,0) for i in range(n)]; passes=0; start=n
    cs=merge_tables(cs)
    while True:
        uf=Parity(n+1)
        for vs,rr in cs:
            if not rr:return None,(),(),passes
            a=rr[0];groups={tuple(0 for _ in rr):(n,0)}
            for j,v in enumerate(vs):
                b=a>>j&1;sig=tuple((r>>j&1)^b for r in rr)
                if sig in groups:
                    u,c=groups[sig]
                    if not uf.union(v,u,b^c):return None,(),(),passes
                else:groups[sig]=(v,b)
        constant,offset=uf.find(n);roots={};mp=[]
        for v in range(n):
            r,b=uf.find(v)
            if r==constant:mp.append((-1,b^offset))
            else:mp.append((roots.setdefault(r,len(roots)),b))
        nn=len(roots)
        if nn==n:return n,cs,tuple(origin),passes
        passes+=1;out=[]
        for vs,rr in cs:
            scope=tuple(sorted({mp[v][0] for v in vs if mp[v][0]>=0})); ix={v:i for i,v in enumerate(scope)};rows=set()
            for r in rr:
                vals={};ok=True
                for j,v in enumerate(vs):
                    k,b=mp[v];z=(r>>j&1)^b
                    if k<0:
                        if z:ok=False;break
                    elif k in vals and vals[k]!=z:ok=False;break
                    else:vals[k]=z
                if ok:rows.add(sum(b<<ix[k] for k,b in vals.items()))
            out.append((scope,tuple(rows)))
        origin=[(-1,b) if v<0 else (mp[v][0],b^mp[v][1]) for v,b in origin]
        n=nn;cs=merge_tables(out)

def lift(w,mp):return sum(((0 if v<0 else w>>v&1)^b)<<i for i,(v,b) in enumerate(mp))

from functools import lru_cache
@lru_cache(maxsize=16384)
def prime_patterns(k,rr):
    """Minimal forbidden partial assignments; 3^k candidates, bounded k only."""
    proj={mask:{r&mask for r in rr} for mask in range(1<<k)}
    out=[]
    for mask in range(1<<k):
        r=mask
        while True:
            if r not in proj[mask] and all((r^(r&b)) in proj[mask^b] for b in (1<<j for j in range(k) if mask>>j&1)):
                out.append((mask,r))
            if not r:break
            r=(r-1)&mask
    return tuple(out)

def renamed_horn(n,cs,arity_cap=8):
    """Exact semantic recognition within arity cap via all prime implicates.
    Every prime implicate of a meet-closed Boolean relation is Horn.
    """
    if any(len(vs)>arity_cap for vs,_ in cs):return 'unknown',None
    requirements=defaultdict(set)
    for vs,rr in cs:
        if not rr:return 'unsat',None
        for mask,r in prime_patterns(len(vs),rr):
            for i,j in combinations(e.bitids(mask),2):
                u,v=vs[i],vs[j];a,b=r>>i&1,r>>j&1
                if u>v:u,v=v,u;a,b=b,a
                requirements[u,v].add(a+2*b)
    req=tuple((vs,tuple(r for r in range(4) if r not in bad)) for vs,bad in requirements.items())
    s=e.two_sat(n,req)
    if s is None:return 'unknown',None
    changed=tuple((vs,tuple(sorted(r^sum((s>>v&1)<<j for j,v in enumerate(vs)) for r in rr))) for vs,rr in cs)
    assert all('meet' in e.classify(len(vs),rr) for vs,rr in changed)
    w=e.horn(n,changed)
    if w is None:return 'unsat',None
    w^=s;assert e.verify(n,cs,w);return 'sat',w

def rename_cnf(n,clauses):
    """Exact recognition of syntactically renamable Horn CNF (quadratic in clause width).
    Signed literals ±(v+1). Delete tautological clauses, deduplicate literals.
    """
    req=defaultdict(set);clean=[]
    for c in clauses:
        c=set(c)
        if any(x==0 or abs(x)>n for x in c):raise ValueError('literal')
        if any(-x in c for x in c):continue
        clean.append(c)
        for x,y in combinations(sorted(c,key=abs),2):
            req[abs(x)-1,abs(y)-1].add(int(x<0)+2*int(y<0))
    s=e.two_sat(n,tuple((vs,tuple(r for r in range(4) if r not in bad)) for vs,bad in req.items()))
    if s is None:return 'unknown',None
    # Horn propagation directly from clauses (no truth table expansion).
    from collections import deque
    heads=[];remaining=[];inc=defaultdict(list);q=deque();on=set()
    for c in clean:
        c=[-x if s>>(abs(x)-1)&1 else x for x in c];pos=[x-1 for x in c if x>0];neg=[-x-1 for x in c if x<0]
        assert len(pos)<=1
        i=len(heads);heads.append(pos[0] if pos else None);remaining.append(len(neg))
        for v in neg:inc[v].append(i)
        if not neg:q.append(i)
    while q:
        i=q.popleft();h=heads[i]
        if h is None:return 'unsat',None
        if h not in on:
            on.add(h)
            for j in inc[h]:
                remaining[j]-=1
                if not remaining[j]:q.append(j)
    w=s^sum(1<<v for v in on)
    assert all(any((w>>(abs(x)-1)&1)==(x>0) for x in c) for c in clean)
    return 'sat',w

def solve(n,cs,*,count=False,max_nodes=256,depth=12,cut=2,forest_pairs=100000):
    """Bounded portfolio. max_nodes limits recursive entries, not all CPU work.
    Each result includes route counts; not a portable proof object for UNSAT.
    """
    start=perf_counter();cs=e.normalize(n,cs);routes=Counter(); stats=Counter()
    def rec(n,cs,d):
        if stats['nodes']>=max_nodes:return 'unknown',None,None
        stats['nodes']+=1
        nn,sub,mp,p=quotient(n,cs);stats['quotient_passes']+=p
        if nn is None:routes['quotient_unsat']+=1;return 'unsat',0,None
        stats['removed_variables']+=n-nn
        def out(st,c,w):return st,c,None if w is None else lift(w,mp)
        if not sub:
            routes['free']+=1;return out('sat',1<<nn if count else None,0)
        if not count:
            st,w,_=e.direct(nn,sub)
            if st!='unknown':routes['schaefer']+=1;return out(st,0 if st=='unsat' else None,w)
        comps=e.components(sub);occ=Counter(v for vs,_ in sub for v in vs)
        if count:
            if sum(c*(c-1)//2 for c in occ.values())<=forest_pairs:
                tabs=tuple((vs,tuple(tuple(r>>j&1 for j in range(len(vs))) for r in rr)) for vs,rr in sub)
                c,z,info=arbol.solve(nn,2,tabs,cap=cut)
                if c is not None:
                    routes['join_forest']+=1;stats['forest_branches']+=info.get('branches',0)
                    return out('sat' if c else 'unsat',c if count or not c else None,None if z is None else sum(b<<i for i,b in enumerate(z)))
            else:stats['forest_skipped']+=1
        if len(comps)>1 or len(occ)<nn:
            routes['components']+=1;total=1<<(nn-len(occ)) if count else None;w=0;unknown=False
            for comp in comps:
                ids=sorted({v for vs,_ in comp for v in vs});ix={v:i for i,v in enumerate(ids)}
                st,c,z=rec(len(ids),tuple((tuple(ix[v] for v in vs),rr) for vs,rr in comp),d)
                if st=='unsat':return out('unsat',0,None)
                if st=='unknown':unknown=True;continue
                if count:total*=c
                w|=sum((z>>i&1)<<v for i,v in enumerate(ids))
            return out('unknown',None,None) if unknown else out('sat',total,w)
        if not count:
            st,w=renamed_horn(nn,sub)
            if st!='unknown':routes['rename_horn']+=1;return out(st,0 if st=='unsat' else None,w)
        if not count:
            if sum(c*(c-1)//2 for c in occ.values())<=forest_pairs:
                tabs=tuple((vs,tuple(tuple(r>>j&1 for j in range(len(vs))) for r in rr)) for vs,rr in sub)
                c,z,info=arbol.solve(nn,2,tabs,cap=cut)
                if c is not None:
                    routes['join_forest']+=1;stats['forest_branches']+=info.get('branches',0)
                    return out('sat' if c else 'unsat',c if count or not c else None,None if z is None else sum(b<<i for i,b in enumerate(z)))
            else:stats['forest_skipped']+=1
        if not count and cut>=0:
            st,w,info=e.solve(nn,sub,k=cut,adaptive=0)
            if st!='unknown':routes['fixed_backdoor']+=1;stats['fixed_branches']+=info.get('branches',0);return out(st,0 if st=='unsat' else None,w)
        if d<=0:return out('unknown',None,None)
        routes['adaptive']+=1;v=max(occ,key=lambda v:(occ[v],-v));total=0;w=None;unknown=False
        for b in (0,1):
            st,c,z=rec(nn,sub+(((v,),(b,)),),d-1)
            if st=='unknown':unknown=True
            elif st=='sat':
                if not count:return out('sat',None,z)
                total+=c
                if w is None:w=z
        if unknown:return out('unknown',None,None)
        if w is None:return out('unsat',0,None)
        return out('sat',total,w)
    st,c,w=rec(n,cs,depth)
    if st=='sat':assert e.verify(n,cs,w)
    return st,c,w,dict(routes=routes,**stats,seconds=perf_counter()-start)
