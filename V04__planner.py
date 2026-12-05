"""V4: exact representation recovery, immutable input plans, native kernels.
Plans store only input-derived constraints; solving is repeated from scratch."""
import ctypes as C,math,time,statistics,sys
from collections import defaultdict
from itertools import product,combinations
from pathlib import Path
import universal as u
from decanta import Constraint,verify,neq
from cierre import infer_cliques
ROOT=Path(__file__).parent
lib=C.CDLL(str(ROOT/'libdecanta.so'))
I=C.c_int;P=C.POINTER(I);LL=C.POINTER(C.c_longlong);U=C.c_uint64;PU=C.POINTER(U);B=C.c_uint8;PB=C.POINTER(B)
def bind(name,types):
    f=getattr(lib,name);f.argtypes=types;f.restype=I;return f
SUD=bind('sudoku_solve',[P,I,I,I,P,LL]);VSUD=bind('sudoku_verify',[P,P,I])
SAT=bind('native_sat',[I,I,P,P,I,P,LL]);VCNF=bind('native_verify_cnf',[I,I,P,P,P,I])
REG=bind('native_regular',[I,I,P,P,P,P,I,I,P,LL]);VREG=bind('native_verify_regular',[I,P,P,P,P,P,I])
GRAPH=bind('native_graph',[I,P,P,I,P,LL]);VGRAPH=bind('native_verify_graph',[I,PB,P,I])
MATCH=bind('native_matching',[I,I,P,P,P,I,P,P,LL])
GEN=bind('native_generic',[I,I,I,P,P,P,P,P,I,P,LL]);VTAB=bind('native_verify_tables',[I,I,I,P,P,P,P,PU,P,I])
SUB=bind('native_subset',[I,PU,U,I,P,LL]);VSUB=bind('native_verify_sum',[I,PU,U,P,I])
def arr(xs,typ=I):
    xs=list(xs);return (typ*len(xs))(*xs)
def pack(rows):
    off=[0];vals=[]
    for r in rows:vals.extend(r);off.append(len(vals))
    return arr(off),arr(vals)
def flat(xs):return arr(x for row in xs for x in row)
SUD_UNITS=[[9*i+j for j in range(9)] for i in range(9)]+[[9*i+j for i in range(9)] for j in range(9)]+[[9*(i+di)+j+dj for di in range(3) for dj in range(3)] for i in range(0,9,3) for j in range(0,9,3)]
SUD_EDGES={p for g in SUD_UNITS for p in combinations(sorted(g),2)}
NEQ9=tuple((a,b) for a,b in product(range(9),repeat=2) if a!=b)
def sudoku_input(n,q,cs):
    if n!=81 or q!=9:return None
    g=[-1]*81;edges=set()
    for c in cs:
        if not isinstance(c,Constraint):return None
        if len(c.vs)==1 and len(c.allowed)==1:
            i=c.vs[0];a=c.allowed[0][0]
            if g[i]>=0 and g[i]!=a:return None
            g[i]=a
        elif len(c.vs)==2 and c.allowed==NEQ9:edges.add(tuple(sorted(c.vs)))
        else:return None
    return g if edges==SUD_EDGES else None

def recover_matching(n,clauses):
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
        for v in q:
            z=adj[v]&left;left-=z;q.extend(z);comp.extend(z)
        if any(len(adj[x])!=len(comp)-1 for x in comp) or len({where[x] for x in comp})!=len(comp):return None
        components.append(comp)
    nbr=[[] for _ in groups]
    for i,comp in enumerate(components):
        for v in comp:nbr[where[v]].append((i,v))
    return nbr,len(components)

def affine_equations(cs):
    out=[]
    for c in cs:
        if not isinstance(c,Constraint):return None
        e=u.affine_relation(len(c.vs),c.allowed)
        if e is None:return None
        for m,b in e:out.append((sum(1<<c.vs[j] for j in u.values(m)),b))
    return out
def affine_from_cnf(cls):
    groups=defaultdict(set)
    for c in cls:
        if not c or len(c)>10 or len({abs(x) for x in c})!=len(c):return None
        t=sorted(c,key=abs);groups[tuple(abs(x)-1 for x in t)].add(tuple(int(x<0) for x in t))
    cs=[]
    for vs,forb in groups.items():
        a=tuple(x for x in product(range(2),repeat=len(vs)) if x not in forb)
        if u.affine_relation(len(vs),a) is None:return None
        cs.append(Constraint(vs,a))
    return affine_equations(cs)

def solve_affine(n,eqs):
    base={}
    for j,(a,b) in enumerate(eqs):
        proof=1<<j
        while a:
            p=a.bit_length()-1
            if p not in base:base[p]=(a,b,proof);break
            x,y,z=base[p];a^=x;b^=y;proof^=z
        if a==0 and b:return -1,None,proof
    s=0
    for p,(a,b,_) in sorted(base.items()):
        if ((a&s).bit_count()&1)!=b:s|=1<<p
    return 1,[(s>>i)&1 for i in range(n)],None

def table_verifier(n,q,cs):
    vo,vs=pack(c.vs for c in cs);templates={};to=[0];vals=[];ids=[]
    for c in cs:
        if not isinstance(c,Constraint) or q**len(c.vs)>1<<64:return None
        k=(id(c.allowed),len(c.vs))
        if k not in templates:
            templates[k]=len(to)-1
            def code(a):
                x=0
                for v in a:x=x*q+v
                return x
            vals.extend(sorted(set(map(code,c.allowed))));to.append(len(vals))
        ids.append(templates[k])
    return (n,q,len(cs),vo,vs,arr(ids),arr(to),arr(vals,U))

def generic_plan(n,q,cs):
    if not 1<=q<=16 or not all(isinstance(c,Constraint) and c.vs for c in cs):return None
    cliques,capped,_=infer_cliques(n,q,cs)
    if any(len(c)>q for c in cliques):return None  # fallback V2 proves this case
    covered={p for c in cliques for p in combinations(c,2)}
    rules=[]
    for c in cs:
        if len(c.vs)==2 and tuple(sorted(c.vs)) in covered and len(c.allowed)==q*(q-1) and all(a!=b for a,b in c.allowed):continue
        rules.append((c.vs,[x for a in c.allowed for x in a],0))
    rules.extend((c,[],1) for c in cliques)
    vo,vs=pack(c[0] for c in rules);ro,rows=pack(c[1] for c in rules)
    return (n,q,len(rules),vo,vs,ro,rows,arr(c[2] for c in rules))

def complete_sum(n,data,bits):
    ws,target,items,rows,fixed=data;a=[None]*n
    for i,x in fixed.items():a[i]=x
    for i,x in zip(items,bits):a[i]=x
    for row in rows:
        for g in row:
            s=sum(a[v] for v in g[:-2]);a[g[-2]]=s&1;a[g[-1]]=s>>1
    return a

def to_cnf_tables(cs):
    out=[]
    for c in cs:
        if isinstance(c,u.Clause):out.append(tuple((v+1)*(2*x-1) for v,x in zip(c.vs,c.signs)));continue
        if not isinstance(c,Constraint) or len(c.vs)>5:return None
        aset=set(c.allowed)
        out.extend(tuple((v+1)*(1-2*x) for v,x in zip(c.vs,a)) for a in product(range(2),repeat=len(c.vs)) if a not in aset)
    return out

class Plan:
    def __init__(self,n,q,cs,limit,kind,args=(),data=None):
        self.n=n;self.q=q;self.cs=cs;self.limit=limit;self.kind=kind;self.args=args;self.data=data
    def solve(self,seconds=3):
        n=self.n;lim=self.limit;k=self.kind;args=self.args;data=self.data
        out=(I*(len(data[0]) if k=='sum' else n))();st=(C.c_longlong*4)()
        cert=None;compact=None;ms=int(seconds*1000);t=time.perf_counter_ns()
        if k=='sudoku':
            # Fast singles and MRV by default, exact uniqueness if requested.
            raw=SUD(args[0],lim,ms,0,out,st)
            status='budget' if raw<0 else 'exact' if raw<lim else 'capped'
            compact=list(out) if raw>0 else None
            return dict(status=status,count=None if raw<0 else raw,witness=compact,compact=compact,stats=list(st),kernel_us=(time.perf_counter_ns()-t)/1e3,certificate=None)
        if k=='sat':raw=SAT(*args,ms,out,st)
        elif k=='matching':
            hall=(I*len(data[0]))();raw=MATCH(*args,n,out,hall,st)
            if raw<0:cert=list(hall)[:st[0]]
        elif k=='graph':
            raw=GRAPH(*args,ms,out,st)
            if raw<0 and 1<=st[0]<=4:cert=list(st)[:3]
        elif k=='sum':
            raw=SUB(*args,ms,out,st)
            if raw<0 and st[0] in (1,3):cert=int(st[0])
        elif k=='regular':raw=REG(*args,ms,4 if n>=1600 else 0,out,st)
        elif k=='generic':raw=GEN(*args,ms,out,st)
        elif k=='affine':
            raw,compact,cert=solve_affine(n,data)
        elif k=='impossible clique':
            raw=-1;cert=data
        else:
            r=u.solve(n,self.q,self.cs,lim,seconds=seconds)
            return dict(status=r['status'],count=r['count'],witness=r['witness'],compact=r['witness'],stats=r.get('detail',{}),kernel_us=(time.perf_counter_ns()-t)/1e3,certificate=None)
        dt=(time.perf_counter_ns()-t)/1e3
        if raw==1 and compact is None:compact=list(out)
        witness=compact
        if raw==1 and k=='graph':
            witness=[0]*n
            for i,v in zip(data[1],compact):witness[i]=v
        if raw==1 and k=='sum':witness=complete_sum(n,data,compact)
        return dict(status='budget' if raw==0 else 'exact' if raw==-1 else 'capped',count=None if raw==0 else int(raw==1),witness=witness,compact=compact,stats=list(st),kernel_us=dt,certificate=cert)
    def compact_verify(self,x,repeat):
        k=self.kind;n=self.n;a=arr(x['compact'])
        if k=='sudoku':return VSUD(self.args[0],a,repeat)==repeat
        if k in ('sat','matching'):
            args=self.data[2] if k=='matching' else self.args
            return VCNF(*args,a,repeat)==repeat
        if k=='regular':return VREG(*self.args[1:],a,repeat)==repeat
        if k=='graph':return VGRAPH(n,self.data[2],a,repeat)==repeat
        if k=='sum':return VSUB(*self.args,a,repeat)==repeat
        if k=='affine':
            val=sum(v<<i for i,v in enumerate(x['compact']))
            return all((val&m).bit_count()%2==b for m,b in self.data)
        if k=='generic':
            return VTAB(*self.data,a,repeat)==repeat
        return u.verify_fast(x['witness'],self.cs,n,self.q)
    def certificate_verify(self,cert):
        k=self.kind
        if k=='matching':
            nbr,r,_=self.data;S=set(cert);N={a for i in S for a,v in nbr[i]};return bool(S) and len(N)<len(S)
        if k=='graph':
            adj,_,_=self.data;typ,a,b=cert;full=(1<<self.n)-1
            if typ==1:return u.connected_components(adj,full,2)>1
            if typ==2:return u.connected_components(adj,full^(1<<a),3)>2
            if typ==3:return sum(z.bit_count()==1 for z in adj)>2
            if typ==4:return u.connected_components(adj,full^(1<<a)^(1<<b),4)>3
        if k=='sum':
            ws,t,*_=self.data;g=math.gcd(*ws)
            if cert==1:return t>sum(ws) or bool(g and t%g)
            if cert==3:
                d=math.gcd(*(w-ws[0] for w in ws))
                return bool(d and all((t-i*ws[0])%d for i in range(len(ws)+1)))
        if k=='affine':
            a=b=0
            for i in u.values(cert):
                z,y=self.data[i];a^=z;b^=y
            return a==0 and b==1
        if k=='impossible clique':return len(cert)>self.q
        return False

def compile_plan(n,q,cs,limit=1):
    g=sudoku_input(n,q,cs)
    if g is not None:return Plan(n,q,cs,limit,'sudoku',(arr(g),))
    if limit!=1:return Plan(n,q,cs,limit,'fallback')
    if q==2:
        if cs and all(isinstance(c,u.RunConstraint) or isinstance(c,Constraint) and len(c.vs)>=7 for c in cs):
            reg=u.recover_regular(cs,time.perf_counter()+15)
            if reg is not None:
                vo,vs=pack(v for v,c in reg);co,cl=pack(c for v,c in reg)
                return Plan(n,q,cs,limit,'regular',(n,len(reg),vo,vs,co,cl))
        cls=u.cnf(n,cs)
        if cls is not None:
            off,lit=pack(cls);cnfargs=(n,len(cls),off,lit);match=recover_matching(n,cls)
            if match is not None:
                nbr,r=match;off,res=pack([j for j,v in edges] for edges in nbr);vs=flat([v for j,v in edges] for edges in nbr)
                return Plan(n,q,cs,limit,'matching',(len(nbr),r,off,res,vs),(nbr,r,cnfargs))
            e=affine_from_cnf(cls)
            if e is not None:return Plan(n,q,cs,limit,'affine',data=e)
            return Plan(n,q,cs,limit,'sat',cnfargs)
        e=affine_equations(cs)
        if e is not None:return Plan(n,q,cs,limit,'affine',data=e)
        data=u.recover_sum(n,cs)
        if data is not None:
            ws,t,*_=data
            if sum(ws)<2**64:return Plan(n,q,cs,limit,'sum',(len(ws),arr(ws,U),t),data)
        cls=to_cnf_tables(cs)
        if cls is not None:
            off,lit=pack(cls);return Plan(n,q,cs,limit,'sat',(n,len(cls),off,lit))
    if q==n and n>=3 and all(isinstance(c,Constraint) for c in cs):
        data=u.recover_path(n,q,cs)
        if data is not None:
            adj,order=data;off,ed=pack(list(u.values(z)) for z in adj)
            matrix=arr((int(bool(z&(1<<j))) for z in adj for j in range(n)),B)
            return Plan(n,q,cs,limit,'graph',(n,off,ed),(adj,order,matrix))
    if q<=16 and all(isinstance(c,Constraint) for c in cs):
        cliques,_,_=infer_cliques(n,q,cs)
        big=next((c for c in cliques if len(c)>q),None)
        if big:return Plan(n,q,cs,limit,'impossible clique',data=big)
        args=generic_plan(n,q,cs);v=table_verifier(n,q,cs)
        if args and v:return Plan(n,q,cs,limit,'generic',args,v)
    return Plan(n,q,cs,limit,'fallback')

def measure_repeat(fn,repeat=1):
    t=time.perf_counter_ns();cpu=time.process_time_ns()
    assert fn(repeat)
    wall=(time.perf_counter_ns()-t)/repeat/1e3;c=(time.process_time_ns()-cpu)/repeat/1e3
    return wall,c
def verify_measure(plan,x):
    if x['count'] is None:return {}
    if x['count']==0:
        cert=x['certificate']
        if cert is None:return {'verify_type':'no independent short certificate'}
        t=time.perf_counter_ns();assert plan.certificate_verify(cert);us=(time.perf_counter_ns()-t)/1e3
        k=max(1,min(1000,int(2000/max(us,.01))))
        t=time.perf_counter_ns();cpu=time.process_time_ns()
        for _ in range(k):assert plan.certificate_verify(cert)
        v=(time.perf_counter_ns()-t)/k/1e3;vc=(time.process_time_ns()-cpu)/k/1e3
        return {'verify_type':'negative certificate (compiled structure)','verify_us':v,'verify_cpu_us':vc,'certificate':cert if isinstance(cert,int) and cert.bit_length()<500 else None}
    if plan.kind in ('affine','fallback'):
        k=1
        if plan.kind=='affine':
            fn=lambda:plan.compact_verify(x,1)
        else:fn=lambda:u.verify_fast(x['witness'],plan.cs,plan.n,plan.q)
        t=time.perf_counter_ns();assert fn();us=(time.perf_counter_ns()-t)/1e3
        k=max(1,min(200,int(2000/max(us,.01))));t=time.perf_counter_ns();cpu=time.process_time_ns()
        for _ in range(k):assert fn()
        v=(time.perf_counter_ns()-t)/k/1e3;vc=(time.process_time_ns()-cpu)/k/1e3
    else:
        # Convert the witness once outside the timed loop; for a fair
        # native kernel/verification comparison the data are already resident.
        a=arr(x['compact']);k=plan.kind;args=plan.args;n=plan.n
        if k=='sudoku':f=lambda r:VSUD(args[0],a,r)==r
        elif k in ('sat','matching'):
            arg=plan.data[2] if k=='matching' else args;f=lambda r:VCNF(*arg,a,r)==r
        elif k=='regular':f=lambda r:VREG(*args[1:],a,r)==r
        elif k=='graph':f=lambda r:VGRAPH(n,plan.data[2],a,r)==r
        elif k=='sum':f=lambda r:VSUB(*args,a,r)==r
        else:f=lambda r:VTAB(*plan.data,a,r)==r
        t=time.perf_counter_ns();assert f(100);rough=(time.perf_counter_ns()-t)/100/1e3
        reps=max(1,min(5000,int(2500/max(rough,.001))))
        measurements=[measure_repeat(f,reps) for _ in range(3)];v=statistics.median(a[0] for a in measurements);vc=statistics.median(a[1] for a in measurements)
    # Independent original semantics, without compact plan equivalence assumed.
    t=time.perf_counter_ns();assert u.verify_fast(x['witness'],plan.cs,plan.n,plan.q);orig=(time.perf_counter_ns()-t)/1e3
    return {'verify_type':'positive witness','verify_us':v,'verify_cpu_us':vc,'original_verify_us':orig}
