"""DECANTA V3: exact structure recognition, representation recovery and a portfolio.
No family labels, generators, or oracle answers are accepted by solve().
Recognizers conservatively reject unmatched structures; original constraints
are checked on every SAT witness. Specialized decision routes are used only
when limit=1; exact/capped counting remains available through V2."""
from time import perf_counter
from itertools import product,combinations
from collections import defaultdict,deque
from pathlib import Path
import subprocess,math,functools
from dataclasses import dataclass
from adaptativo import solve as v2, Knowledge, values
from decanta import Constraint,verify
ROOT=Path(__file__).resolve().parent
class Timeout(Exception):pass
def check(deadline):
    if perf_counter()>deadline:raise Timeout

@functools.lru_cache(256)
def missing_bool(arity,allowed):
    if arity>16:return None
    aset=set(allowed)
    if len(aset)!=(1<<arity)-1:return None
    # XOR of all binary indices is zero for arity >= 2.
    v=0
    for a in aset:
        b=0
        for x in a:b=(b<<1)|x
        v^=b
    if arity==1:v^=1
    return tuple((v>>(arity-1-j))&1 for j in range(arity))

@dataclass(frozen=True)
class Clause:
    """Compact table complement: one forbidden tuple, never materialized."""
    vs: tuple
    signs: tuple
    def check(self,a):return any(a[v]==s for v,s in zip(self.vs,self.signs))

def cnf(n,cs):
    out=[]
    for c in cs:
        if isinstance(c,Clause):
            out.append(tuple((v+1)*(2*s-1) for v,s in zip(c.vs,c.signs)));continue
        if isinstance(c,RunConstraint):return None
        a=missing_bool(len(c.vs),c.allowed)
        if a is None:return None
        out.append(tuple((v+1)*(1-2*x) for v,x in zip(c.vs,a)))
    return out

def pigeon(n,clauses):
    """Recognize disjoint positive OR groups and pairwise negative conflicts.
    Cross-group conflict components must each be a complete conflict clique.
    Then choosing one literal in each group is exactly a resource matching."""
    groups=[tuple(x-1 for x in c) for c in clauses if c and all(x>0 for x in c)]
    negatives=[tuple(-x-1 for x in c) for c in clauses if len(c)==2 and all(x<0 for x in c)]
    if len(groups)+len(negatives)!=len(clauses) or not groups:return None
    where={}
    for i,g in enumerate(groups):
        for x in g:
            if x in where:return None
            where[x]=i
    if len(where)!=n:return None
    adj=[set() for _ in range(n)]
    for i,j in negatives:
        if i==j:return None
        if where[i]!=where[j]:adj[i].add(j);adj[j].add(i)
    left=set(range(n));components=[]
    while left:
        v=left.pop();q=[v];comp=[v]
        for u in q:
            nxt=adj[u]&left;left-=nxt;q.extend(nxt);comp.extend(nxt)
        if any(len(adj[x])!=len(comp)-1 for x in comp):return None
        if len({where[x] for x in comp})!=len(comp):return None
        components.append(comp)
    neighbor=[{} for _ in groups]
    for j,comp in enumerate(components):
        for x in comp:neighbor[where[x]][j]=x
    assign={}
    def augment(i,seen):
        for j in neighbor[i]:
            if j in seen:continue
            seen.add(j)
            if j not in assign or augment(assign[j],seen):
                assign[j]=i;return True
        return False
    for i in sorted(range(len(groups)),key=lambda i:len(neighbor[i])):
        if not augment(i,set()):return (0,None,{'groups':len(groups),'resources':len(components)})
    a=[0]*n
    for j,i in assign.items():a[neighbor[i][j]]=1
    return 1,a,{'groups':len(groups),'resources':len(components)}

def sat_cdcl(n,clauses,deadline):
    binary=ROOT/'cdcl'
    if not binary.exists():
        subprocess.run(['g++','-O3','-std=c++17',str(ROOT/'cdcl.cpp'),'-o',str(binary)],check=True)
    check(deadline)
    dimacs=f'p cnf {n} {len(clauses)}\n'+'\n'.join(' '.join(map(str,c))+' 0' for c in clauses)+'\n'
    if n>=120 and all(len(c)>=2 and len({abs(x) for x in c})==len(c) for c in clauses):
        local=ROOT/'local'
        if not local.exists():
            subprocess.run(['g++','-O3','-std=c++17',str(ROOT/'local.cpp'),'-o',str(local)],check=True)
        ms=max(1,int((deadline-perf_counter())*400))
        try:
            r=subprocess.run([str(local),str(ms)],input=dimacs,text=True,capture_output=True,check=True,timeout=ms/1000+.2)
            lines=r.stdout.splitlines();st,flips,restarts=map(int,lines[0].split())
            if st==1:return 1,list(map(int,lines[1].split())),{'route':'local witness','flips':flips,'restarts':restarts}
        except subprocess.TimeoutExpired:pass
    check(deadline);ms=max(1,int((deadline-perf_counter())*1000))
    try:
        r=subprocess.run([str(binary),str(ms)],input=dimacs,text=True,capture_output=True,check=True,timeout=ms/1000+0.25)
    except subprocess.TimeoutExpired:raise Timeout
    rows=r.stdout.splitlines()
    st,conf,dec=map(int,rows[0].split())
    if st==0:raise Timeout
    return int(st==1),list(map(int,rows[1].split())) if st==1 else None,{'route':'CDCL','conflicts':conf,'decisions':dec}

GATES={}
for k in (4,5):
    GATES[k]=frozenset(a for a in product(range(2),repeat=k) if sum(a[:-2])==a[-2]+2*a[-1])
def recover_sum(n,cs):
    """Recover a ripple-carry sum from constraints, without names/order of
    variables or clauses; using each table's exact input/output positions."""
    fixed={};gates=[]
    for c in cs:
        if isinstance(c,(Clause,RunConstraint)):return None
        k=len(c.vs)
        if k==1 and len(c.allowed)==1:
            v=c.vs[0];x=c.allowed[0][0]
            if v in fixed and fixed[v]!=x:return None
            fixed[v]=x
        elif k in GATES and frozenset(c.allowed)==GATES[k]:gates.append(c.vs)
        else:return None
    if not gates:return None
    cin={};cout={};outs=set()
    for g in gates:
        if g[-3] in cin or g[-1] in cout or g[-2] in outs or g[-1] in outs:return None
        cin[g[-3]]=g;cout[g[-1]]=g;outs.update(g[-2:])
    starts=[v for v in cin if v not in cout]
    rows=[];visited=set()
    for v in starts:
        if fixed.get(v)!=0:return None
        row=[]
        while v in cin:
            g=cin[v]
            if g in visited:return None
            visited.add(g);row.append(g);v=g[-1]
        if fixed.get(v)!=0:return None
        rows.append(row)
    if len(visited)!=len(gates) or not rows:return None
    B=len(rows[0])
    if any(len(r)!=B for r in rows):return None
    by_input={};all_outputs={tuple(g[-2] for g in r) for r in rows}
    for r in rows:
        inp=tuple(g[0] for g in r)
        if inp in by_input:return None
        by_input[inp]=r
    start=[a for a in by_input if a not in all_outputs]
    if len(start)!=1 or any(fixed.get(v)!=0 for v in start[0]):return None
    state=start[0];ordered=[];items=[];weights=[];roles=set(state);expected_fixed=set(state)
    if len(roles)!=B:return None
    while state in by_input:
        row=by_input[state]
        if len(ordered)>=len(rows):return None
        used={g[1] for g in row if len(g)==5}
        if len(used)!=1:return None
        item=next(iter(used))
        if item in roles:return None
        weight=sum(1<<j for j,g in enumerate(row) if len(g)==5)
        newstate=tuple(g[-2] for g in row)
        chain=[row[0][-3]]+[g[-1] for g in row]
        newroles={item,*newstate,*chain}
        if len(newroles)!=1+B+B+1 or newroles&roles:return None
        roles|=newroles;expected_fixed.update((chain[0],chain[-1]))
        ordered.append(row);items.append(item);weights.append(weight);state=newstate
    if len(ordered)!=len(rows) or not all(v in fixed for v in state):return None
    expected_fixed.update(state)
    if expected_fixed!=set(fixed) or roles!=set(range(n)):return None
    target=sum(fixed[v]<<j for j,v in enumerate(state))
    return weights,target,items,ordered,fixed

def subset_search(ws,target,deadline):
    """Exact meet-in-the-middle, with modular/bound pruning and compact
    target-indexed dynamic programming when the numerical range is small."""
    if target<0 or target>sum(ws) or (g:=math.gcd(*ws)) and target%g:return None,'bounds/gcd'
    if target==0:return [0]*len(ws),'zero'
    # Dense bitset DP: save prefixes, reconstruct a witness.
    if target<=5_000_000 and target*len(ws)<=300_000_000:
        mask=(1<<(target+1))-1;p=[1]
        for w in ws:
            check(deadline);p.append((p[-1]|(p[-1]<<w if w<=target else 0))&mask)
        if not p[-1]>>target&1:return None,'bitset DP'
        a=[0]*len(ws)
        for i in range(len(ws)-1,-1,-1):
            if not p[i]>>target&1:a[i]=1;target-=ws[i]
        return a,'bitset DP'
    # Recognize a simple congruence obstruction using differences: every
    # subset of cardinality k has sum k*w0 modulo gcd(wi-w0).
    d=math.gcd(*(w-ws[0] for w in ws))
    if d and all((target-k*ws[0])%d for k in range(len(ws)+1)):
        return None,'cardinality congruence'
    extended=46<len(ws)<=50 and deadline-perf_counter()>=15
    if (28<len(ws)<=46 or extended) and sum(ws)<2**64:
        name='mitm_ext' if extended else 'mitm'
        binary=ROOT/name
        if not binary.exists():
            subprocess.run(['g++','-O3','-std=c++17',str(ROOT/(name+'.cpp')),'-o',str(binary)],check=True)
        check(deadline);ms=max(1,int((deadline-perf_counter())*1000))
        try:
            r=subprocess.run([str(binary),str(ms)],input=f"{len(ws)} {target}\n"+' '.join(map(str,ws)),text=True,capture_output=True,check=True,timeout=ms/1000+.25)
        except subprocess.TimeoutExpired:raise Timeout
        out=r.stdout.splitlines()
        if out[0]=='0':raise Timeout
        return (list(map(int,out[1].split())) if out[0]=='1' else None),'extended meet-in-middle' if extended else 'compiled meet-in-middle'
    m=len(ws)//2
    if m>20:raise Timeout
    left={0:0}
    for i,w in enumerate(ws[:m]):
        check(deadline);new={s+w:bits|(1<<i) for s,bits in left.items() if s+w<=target}
        left.update(new)
    right=ws[m:];previous=0;s=0
    for k in range(1<<len(right)):
        if k%4096==0:check(deadline)
        gray=k^(k>>1)
        if k:
            t=gray^previous;i=t.bit_length()-1;s+=right[i] if gray&t else -right[i]
        previous=gray
        if target-s in left:
            bits=left[target-s];return [(bits>>i)&1 for i in range(m)]+[(gray>>i)&1 for i in range(len(right))],'meet-in-middle'
    return None,'meet-in-middle'

def solve_sum(n,data,deadline):
    ws,target,items,rows,fixed=data
    bits,method=subset_search(ws,target,deadline)
    extra={'items':len(ws),'target_bits':target.bit_length(),'representation':method}
    if bits is None:return 0,None,extra
    a=[None]*n
    for v,x in fixed.items():a[v]=x
    for v,x in zip(items,bits):a[v]=x
    for row in rows:
        for g in row:
            s=sum(a[v] for v in g[:-2]);a[g[-2]]=s&1;a[g[-1]]=s>>1
    return 1,a,extra

def recover_path(n,q,cs):
    # Full permutation + same symmetric adjacency relation along one chain.
    if n!=q or n<3:return None
    neq=set();edge_rules=[]
    allowed_neq=frozenset((i,j) for i in range(n) for j in range(n) if i!=j)
    templates={}
    for c in cs:
        if len(c.vs)!=2:return None
        key=id(c.allowed)
        if key not in templates:
            a=frozenset(c.allowed);templates[key]=(a==allowed_neq,a)
        isneq,a=templates[key]
        if isneq:neq.add(tuple(sorted(c.vs)))
        else:edge_rules.append((c.vs,a))
    if len(neq)!=n*(n-1)//2 or len(edge_rules)!=n-1:return None
    edges=edge_rules[0][1]
    if any(a!=edges for _,a in edge_rules) or any(i==j or (j,i) not in edges for i,j in edges):return None
    links=[[] for _ in range(n)]
    for (i,j),a in edge_rules:links[i].append(j);links[j].append(i)
    ends=[i for i in range(n) if len(links[i])==1]
    if len(ends)!=2 or any(len(z)>2 for z in links):return None
    order=[];prev=-1;u=ends[0]
    while u!=-1:
        order.append(u)
        if len(order)>n:return None
        nxt=next((v for v in links[u] if v!=prev),-1);prev,u=u,nxt
    if len(order)!=n:return None
    adj=[0]*n
    for i,j in edges:adj[i]|=1<<j
    return adj,order

def connected_components(adj,mask,stop=3):
    c=0
    while mask:
        c+=1
        if c>=stop:return c
        visit=mask&-mask;mask^=visit
        while visit:
            v=(visit&-visit).bit_length()-1;visit^=1<<v
            new=adj[v]&mask;mask^=new;visit|=new
    return c

def solve_path(n,data,deadline):
    adj,order=data;full=(1<<n)-1
    if connected_components(adj,full,2)>1:return 0,None,{'certificate':'disconnected','states':0}
    # Deleting any vertex of a Hamilton path leaves at most two connected components.
    for i in range(n):
        if connected_components(adj,full^(1<<i),3)>2:return 0,None,{'certificate':'articulation','states':0}
    # Tarjan on G-u for each u: count the components after deleting
    # a second vertex. O(n*(n+E)) instead of checking all pairs by BFS.
    if n<=500:
        for u in range(n):
            check(deadline)
            disc=[-1]*n;low=[0]*n;pieces=[0]*n;clock=0;components=0
            def visit(v,parent):
                nonlocal clock
                disc[v]=low[v]=clock;clock+=1
                children=0;separating=0
                for w in values(adj[v]&~(1<<u)):
                    if w==parent:continue
                    if disc[w]<0:
                        children+=1;visit(w,v);low[v]=min(low[v],low[w])
                        if low[w]>=disc[v]:separating+=1
                    else:low[v]=min(low[v],disc[w])
                pieces[v]=children if parent<0 else separating+1
            for v in range(n):
                if v!=u and disc[v]<0:components+=1;visit(v,-1)
            if any(components-1+pieces[v]>3 for v in range(n) if v!=u):
                return 0,None,{'certificate':'separator of size 2','states':0}
    leaves=[i for i in range(n) if adj[i].bit_count()==1]
    if len(leaves)>2:return 0,None,{'certificate':'degree one','states':0}
    # Pósa-like endpoint rotations give a fast constructive attempt.
    # Failure is not a proof; exact DFS follows with the remaining budget.
    if n>=50:
        import random
        rng=random.Random(913)
        end=perf_counter()+min(.6,max(0,deadline-perf_counter())*.25)
        tried=0
        while perf_counter()<end:
            tried+=1;u=leaves[0] if leaves else rng.randrange(n)
            path=[u];used=1<<u;stuck=0
            while len(path)<n and stuck<8*n and perf_counter()<end:
                rem=full^used
                avail=adj[path[-1]]&rem
                if not avail and adj[path[0]]&rem:path.reverse();avail=adj[path[-1]]&rem
                if avail:
                    cand=list(values(avail));v=min(cand,key=lambda v:((adj[v]&rem).bit_count(),rng.random()))
                    path.append(v);used|=1<<v;stuck=0;continue
                # A chord from the endpoint to an earlier vertex lets us
                # reverse the tail and expose a new endpoint.
                moves=[i for i in range(len(path)-2) if adj[path[-1]]&(1<<path[i])]
                if not moves:
                    path.reverse();stuck+=1;continue
                good=[i for i in moves if adj[path[i+1]]&rem]
                i=rng.choice(good or moves);path[i+1:]=reversed(path[i+1:]);stuck+=1
                if stuck%17==0:path.reverse()
            if len(path)==n:
                a=[0]*n
                for i,v in zip(order,path):a[i]=v
                return 1,a,{'route':'endpoint rotations','restarts':tried}
    cache=set();states=0
    def dfs(u,remaining):
        nonlocal states
        states+=1
        if states%256==0:check(deadline)
        if not remaining:return [u]
        key=(u,remaining)
        if key in cache:return None
        reachable=adj[u]&remaining
        if not reachable or connected_components(adj,remaining,2)>1:return None
        # In the induced path on remaining U {u}, at most one remaining
        # vertex may be of degree 1 (the far endpoint).
        rs=remaining|(1<<u);last=0
        for v in values(remaining):
            d=(adj[v]&rs).bit_count()
            if d==0:return None
            if d==1:
                last+=1
                if last>1:return None
        for v in sorted(values(reachable),key=lambda v:(adj[v]&remaining).bit_count()):
            out=dfs(v,remaining^(1<<v))
            if out is not None:return [u]+out
        if len(cache)<500000:cache.add(key)
        return None
    starts=leaves[:1] if leaves else sorted(range(n),key=lambda i:adj[i].bit_count())
    for u in starts:
        check(deadline);path=dfs(u,full^(1<<u))
        if path:
            a=[0]*n
            for i,v in zip(order,path):a[i]=v
            return 1,a,{'states':states,'memo':len(cache)}
    return 0,None,{'states':states,'memo':len(cache)}

def bitrow(a):return sum(x<<j for j,x in enumerate(a))
@functools.lru_cache(256)
def affine_relation(k,allowed):
    """Return exact local affine equations, or None if not an affine subspace."""
    if k>16:return None
    if not allowed:return ((0,1),)
    ys={bitrow(a) for a in allowed};origin=next(iter(ys));basis={}
    for y in ys:
        x=y^origin
        while x:
            p=x.bit_length()-1
            if p in basis:x^=basis[p]
            else:basis[p]=x;break
    if len(ys)!=1<<len(basis):return None
    # Nullspace of the linear span: enumerate free coordinates one at a time.
    equations=[]
    for f in range(k):
        if f in basis:continue
        a=1<<f
        for p,b in sorted(basis.items()):
            if (a&b).bit_count()%2:a|=1<<p
        equations.append((a,(a&origin).bit_count()%2))
    return tuple(equations)

def solve_affine(n,cs):
    basis={};equations=[]
    for c in cs:
        if isinstance(c,(Clause,RunConstraint)):return None
        eq=affine_relation(len(c.vs),c.allowed)
        if eq is None:return None
        for mask,rhs in eq:
            equations.append((sum(1<<c.vs[j] for j in values(mask)),rhs))
    for a,b in equations:
        while a:
            p=a.bit_length()-1
            if p not in basis:basis[p]=(a,b);break
            x,y=basis[p];a^=x;b^=y
        if not a and b:return 0,None,{'equations':len(equations),'rank_before_conflict':len(basis)}
    sol=0
    for p,(a,b) in sorted(basis.items()):
        if (a&sol).bit_count()%2!=b:sol|=1<<p
    return 1,[(sol>>i)&1 for i in range(n)],{'equations':len(equations),'rank':len(basis)}

def run_signature(a):
    return tuple(map(len,filter(None,bytes(a).split(b'\x00'))))
@dataclass(frozen=True)
class RunConstraint:
    vs: tuple
    clue: tuple
    def check(self,a):return run_signature(a[v] for v in self.vs)==self.clue

def recover_regular(cs,deadline):
    if not cs or not all(isinstance(c,RunConstraint) or 7<=len(c.vs)<=62 for c in cs):return None
    out=[]
    for c in cs:
        check(deadline)
        k=len(c.vs)
        if not 1<=k<=62:return None
        if isinstance(c,RunConstraint):
            clue=c.clue
            if any(x<=0 for x in clue) or sum(clue)+len(clue)-1>k:return None
        else:
            if not c.allowed:return None
            clue=run_signature(c.allowed[0]);r=len(clue)
            total=math.comb(k-sum(clue)+1,r) if r else 1
            if len(c.allowed)!=total:return None
            seen=set()
            for j,a in enumerate(c.allowed):
                if j%4096==0:check(deadline)
                if run_signature(a)!=clue or a in seen:return None
                seen.add(a)
        out.append((c.vs,clue))
    return out

def solve_regular(n,rules,deadline):
    name='regular_alt' if n>=1600 else 'regular'
    binary=ROOT/name
    if not binary.exists():
        subprocess.run(['g++','-O3','-std=c++17',str(ROOT/(name+'.cpp')),'-o',str(binary)],check=True)
    check(deadline)
    txt=f'{n} {len(rules)}\n'+'\n'.join(' '.join(map(str,(len(vs),len(c),*vs,*c))) for vs,c in rules)+'\n'
    ms=max(1,int((deadline-perf_counter())*1000))
    try:
        r=subprocess.run([str(binary),str(ms)]+(['4'] if n>=1600 else []),input=txt,text=True,capture_output=True,check=True,timeout=ms/1000+.2)
    except subprocess.TimeoutExpired:raise Timeout
    lines=r.stdout.splitlines();st,nodes,checks,probes=map(int,lines[0].split())
    if st==0:raise Timeout
    return int(st==1),list(map(int,lines[1].split())) if st==1 else None,dict(nodes=nodes,checks=checks,probes=probes)

def reconstruct_affine_cnf(n,clauses):
    # Clauses with the same scope can encode an affine table. Recover exactly
    # by excluding all forbidden assignments, even after variable permutation.
    groups=defaultdict(set)
    for c in clauses:
        if not c or len(c)>10 or len({abs(x) for x in c})!=len(c):return None
        t=sorted(c,key=abs);groups[tuple(abs(x)-1 for x in t)].add(tuple(int(x<0) for x in t))
    cs=[]
    for vs,forb in groups.items():
        k=len(vs);allowed=tuple(a for a in product(range(2),repeat=k) if a not in forb)
        if affine_relation(k,allowed) is None:return None
        cs.append(Constraint(vs,allowed))
    return solve_affine(n,cs)

def solve_2sat(n,clauses):
    if any(len(c)>2 for c in clauses):return None
    g=[[] for _ in range(2*n)];rev=[[] for _ in g]
    def ix(x):return 2*(abs(x)-1)+int(x<0)
    def edge(a,b):g[a].append(b);rev[b].append(a)
    for c in clauses:
        if not c:return 0,None,{'scc':0}
        x=ix(c[0]);y=ix(c[-1]);edge(x^1,y);edge(y^1,x)
    seen=set();order=[]
    for root in range(2*n):
        if root in seen:continue
        seen.add(root);todo=[(root,0)]
        while todo:
            u,j=todo[-1]
            if j==len(g[u]):order.append(u);todo.pop();continue
            v=g[u][j];todo[-1]=(u,j+1)
            if v not in seen:seen.add(v);todo.append((v,0))
    comp=[-1]*(2*n);k=0
    for root in reversed(order):
        if comp[root]>=0:continue
        comp[root]=k;todo=[root]
        for u in todo:
            for v in rev[u]:
                if comp[v]<0:comp[v]=k;todo.append(v)
        k+=1
    if any(comp[2*i]==comp[2*i+1] for i in range(n)):return 0,None,{'scc':k}
    return 1,[int(comp[2*i]>comp[2*i+1]) for i in range(n)],{'scc':k}

def verify_fast(a,cs,n,q):
    if a is None or len(a)!=n or any(not 0<=x<q for x in a):return False
    tables={}
    for c in cs:
        if isinstance(c,Constraint) and len(c.allowed)>128:
            i=id(c.allowed)
            if i not in tables:tables[i]=set(c.allowed)
            if tuple(a[v] for v in c.vs) not in tables[i]:return False
        elif not c.check(a):return False
    return True

def solve(n,q,cs,limit=1,knowledge=None,seconds=3):
    start=perf_counter();deadline=start+seconds
    method='V2';detail={}
    def result(count,a,status=None):
        assert a is None or verify_fast(a,cs,n,q),(method,'bad witness')
        return dict(status=status or ('exact' if count<limit else 'capped'),count=count,witness=a,method=method,ms=(perf_counter()-start)*1000,detail=detail)
    try:
        if limit==1:
            if q==2:
                # Try a regular-language representation for long relations.
                if cs and all(isinstance(c,RunConstraint) or (not isinstance(c,Clause) and len(c.vs)>=16) for c in cs):
                    reg=recover_regular(cs,deadline)
                    if reg is not None:
                        method='regular recovery';count,a,detail=solve_regular(n,reg,deadline);return result(count,a)
                # Try recognition of clauses first, then arithmetic circuits.
                cls=cnf(n,cs)
                if cls is not None:
                    p=pigeon(n,cls)
                    if p is not None:
                        method='matching';count,a,detail=p;return result(count,a)
                    b=solve_2sat(n,cls)
                    if b is not None:
                        method='implication graph';count,a,detail=b;return result(count,a)
                    b=reconstruct_affine_cnf(n,cls)
                    if b is not None:
                        method='affine recovery from CNF';count,a,detail=b;return result(count,a)
                    method='SAT portfolio';count,a,detail=sat_cdcl(n,cls,deadline);return result(count,a)
                a=solve_affine(n,cs)
                if a is not None:
                    method='affine recovery';count,w,detail=a;return result(count,w)
                data=recover_sum(n,cs)
                if data is not None:
                    method='arithmetic recovery';count,a,detail=solve_sum(n,data,deadline);return result(count,a)
            if q==n and n>=3:
                data=recover_path(n,q,cs)
                if data is not None:
                    method='graph recovery';count,a,detail=solve_path(n,data,deadline);return result(count,a)
        check(deadline)
        if any(isinstance(c,(Clause,RunConstraint)) for c in cs):
            # Materialize only safely small mixed constraints for V2.
            tmp=[]
            for c in cs:
                if isinstance(c,(Clause,RunConstraint)):
                    if len(c.vs)>16:raise Timeout
                    tmp.append(Constraint(c.vs,tuple(a for a in product(range(2),repeat=len(c.vs)) if c.check(dict(zip(c.vs,a))))))
                else:tmp.append(c)
            cs=tmp
        v=v2(n,q,cs,limit,knowledge,seconds=max(.001,deadline-perf_counter()))
        return dict(v,method=method,ms=(perf_counter()-start)*1000,detail={k:v[k] for k in ('nodes','branches','propagations')})
    except Timeout:return result(None,None,'budget')
