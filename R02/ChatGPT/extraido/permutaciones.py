"""Cociente exacto CSP explícito por biyecciones parciales locales."""
from itertools import combinations,product
from collections import Counter,defaultdict

def inverse(p):return tuple(p.index(a) for a in range(len(p)))
def extension(rr,i,j,q):
    f={};g={}
    for r in rr:
        a,b=r[i],r[j]
        if (a in f and f[a]!=b) or (b in g and g[b]!=a):return None
        f[a]=b;g[b]=a
    f.update(zip([a for a in range(q) if a not in f],[b for b in range(q) if b not in g]))
    return tuple(f[a] for a in range(q))
def quotient(n,q,cs):
    if n<0 or q<2:raise ValueError('domain')
    cs=[(tuple(vs),tuple(sorted(set(map(tuple,rr))))) for vs,rr in cs]
    for vs,rr in cs:
        if len(set(vs))!=len(vs) or any(not 0<=v<n for v in vs) or any(len(r)!=len(vs) or any(not 0<=a<q for a in r) for r in rr):raise ValueError('input')
        if not rr:return None,[],[],[],{'reason':'empty_relation'}
    adj=[[] for _ in range(n)];e=0
    for vs,rr in cs:
        for i,j in combinations(range(len(vs)),2):
            p=extension(rr,i,j,q)
            if p is not None:
                u,v=vs[i],vs[j];adj[u].append((v,p));adj[v].append((u,inverse(p)));e+=1
    ids=[-1]*n;maps=[None]*n;allowed=[]
    for root in range(n):
        if ids[root]>=0:continue
        c=len(allowed);allowed.append(set(range(q)));ids[root]=c;maps[root]=tuple(range(q));stack=[root]
        while stack:
            u=stack.pop()
            for v,p in adj[u]:
                m=tuple(p[a] for a in maps[u])
                if ids[v]<0:ids[v]=c;maps[v]=m;stack.append(v)
                else:allowed[c].intersection_update(a for a in range(q) if maps[v][a]==m[a])
    st={'classes':len(allowed),'edges':e}
    if any(not s for s in allowed):return None,[],[],[],dict(st,reason='cycle')
    inv=list(map(inverse,maps));out={}
    for vs,rr in cs:
        scope=tuple(sorted({ids[v] for v in vs}));ix={c:i for i,c in enumerate(scope)};rs=set()
        for row in rr:
            vals=[-1]*len(scope)
            for v,b in zip(vs,row):
                a=inv[v][b];c=ids[v];j=ix[c]
                if a not in allowed[c] or vals[j] not in (-1,a):break
                vals[j]=a
            else:rs.add(tuple(vals))
        if scope in out:out[scope]&=rs
        else:out[scope]=rs
        if not out[scope]:return None,[],[],[],dict(st,reason='projection')
    for c,s in enumerate(allowed):
        if len(s)<q:
            rr={(a,) for a in s};out[(c,)]=out.get((c,),rr)&rr
            if not out[(c,)]:return None,[],[],[],dict(st,reason='domain')
    sub=[(vs,tuple(sorted(rr))) for vs,rr in out.items() if len(rr)!=q**len(vs)]
    return len(allowed),sub,ids,maps,st

def lift(w,ids,maps):return tuple(p[w[c]] for c,p in zip(ids,maps))
def verify(w,cs):return all(tuple(w[v] for v in vs) in rr for vs,rr in cs)
def count_components(n,q,cs,cap,omit=-1):
    p=list(range(n))
    def root(v):
        while p[v]!=v:p[v]=p[p[v]];v=p[v]
        return v
    for vs,rr in cs:
        if not rr:return 0,None
        if vs:
            for v in vs[1:]:p[root(v)]=root(vs[0])
    groups=defaultdict(list);rels=defaultdict(list)
    for v in range(n):
        if v!=omit:groups[root(v)].append(v)
    for vs,rr in cs:
        if vs:rels[root(vs[0])].append((vs,rr))
    total=1;w=[0]*n;unknown=False
    for g,vs in groups.items():
        if not rels[g]:total*=q**len(vs);continue
        if q**len(vs)>cap:unknown=True;continue
        ix={v:j for j,v in enumerate(vs)};rr2=[(tuple(ix[v] for v in s),set(rr)) for s,rr in rels[g]];cnt=0;first=None
        for a in product(range(q),repeat=len(vs)):
            if verify(a,rr2):
                cnt+=1
                if first is None:first=a
        if not cnt:return 0,None
        total*=cnt
        for v,a in zip(vs,first):w[v]=a
    return (None,None) if unknown else (total,tuple(w))
def solve(n,q,cs,cap=4096):
    nn,sub,ids,maps,st=quotient(n,q,cs)
    if nn is None:return 0,None,st
    c,w=count_components(nn,q,sub,cap);st['route']='components'
    if c is None:
        freq=Counter(v for vs,_ in sub for v in vs);v=max(freq,key=lambda x:(freq[x],-x));total=0;first=None;unknown=False
        for a in range(q):
            r2=[]
            for vs,rr in sub:
                if v not in vs:r2.append((vs,rr));continue
                j=vs.index(v);rows=tuple(r[:j]+r[j+1:] for r in rr if r[j]==a)
                if not rows:break
                r2.append((vs[:j]+vs[j+1:],rows))
            else:
                c,w=count_components(nn,q,r2,cap,v)
                if c is None:unknown=True;continue
                total+=c
                if c and first is None:first=w[:v]+(a,)+w[v+1:]
        c,w=(None,None) if unknown else (total,first);st['route']='selector'
    if c:w=lift(w,ids,maps);assert verify(w,cs)
    return c,w,st
