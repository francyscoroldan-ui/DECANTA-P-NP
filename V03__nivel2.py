"""Fresh escalation: no expected answers or family labels passed to the solver."""
import json,random,math
from itertools import combinations,product
from pathlib import Path
from time import perf_counter
from decanta import *
from universal import solve,Knowledge,Clause,RunConstraint,recover_sum
from estres import row_patterns
from prueba import runs
R=random.Random(20261206); K=Knowledge();ROOT=Path(__file__).resolve().parent;rows=[]
def run(f,label,n,q,cs,e,oracle):
    # Randomize variable labels and order of constraints. This tests structure
    # recovery, not recognition by the generator's original numbering.
    p=list(range(n));R.shuffle(p);cs=[Clause(tuple(p[v] for v in c.vs),c.signs) if isinstance(c,Clause) else RunConstraint(tuple(p[v] for v in c.vs),c.clue) if isinstance(c,RunConstraint) else Constraint(tuple(p[v] for v in c.vs),c.allowed) for c in cs];R.shuffle(cs)
    t=perf_counter();x=solve(n,q,cs,1,K,seconds=3)
    if x['status']!='budget':
        assert x['count']==e,(f,label,x)
        if e:assert verify(x['witness'],cs,n,q)
    row=dict(family=f,label=label,n=n,q=q,constraints=len(cs),expected=e,oracle=oracle,**x);rows.append(row)
    print(f,label,x['method'],x['status'],round(x['ms'],2),x['detail'],flush=True)
    json.dump(rows,open(ROOT/'resultados_nivel2.json','w'),indent=2)
def sat(n,k,d):
    w=[R.randrange(2) for _ in range(n)];cs=[]
    for _ in range(round(d*n)):
        vs=tuple(R.sample(range(n),k))
        while True:
            s=tuple(R.randrange(2) for _ in vs)
            if any(w[v]==a for v,a in zip(vs,s)):break
        cs.append(Clause(vs,s))
    return cs
def match_case(groups,resources,positive):
    # Compact clauses, irregular sparse bipartite graph; if negative all
    # groups share fewer resources; if positive include a distinct assignment.
    nbr=[sorted(set(R.sample(range(resources),min(8,resources)))|({i} if positive else set())) for i in range(groups)]
    slots=[[] for _ in range(resources)];cs=[];n=0
    for rr in nbr:
        vs=tuple(range(n,n+len(rr)));n+=len(rr)
        cs.append(Clause(vs,(1,)*len(vs)))
        for i,j in combinations(vs,2):cs.append(Clause((i,j),(0,0)))
        for v,j in zip(vs,rr):slots[j].append(v)
    for ids in slots:
        for i,j in combinations(ids,2):cs.append(Clause((i,j),(0,0)))
    return n,cs
def path_case(n,mode):
    if mode=='path':
        es={e for i,j in combinations(range(n),2) if R.random()<2.0/n for e in ((i,j),(j,i))}
        p=R.sample(range(n),n);es|={e for i,j in zip(p,p[1:]) for e in ((i,j),(j,i))}
    else:
        k=2 if mode=='2-cut' else 1;groups=k+2
        es={e for i,j in combinations(range(k,n),2) if (i-k)%groups==(j-k)%groups and (j-i==groups or R.random()<.2) for e in ((i,j),(j,i))}
        for z in range(k):
            for j in range(k,k+groups):es|={(z,j),(j,z)}
        if k==2:es|={(0,1),(1,0)}
    # Shared table templates prevent materializing the same n^2 tuples thousands of times.
    a=tuple((i,j) for i in range(n) for j in range(n) if i!=j);b=tuple(sorted(es))
    return [Constraint((i,j),a) for i,j in combinations(range(n),2)]+[Constraint((i,i+1),b) for i in range(n-1)]
def sum_case(ws,t):
    B=max(1,sum(ws).bit_length());n=len(ws)
    def alloc():
        nonlocal n
        i=n;n+=1;return i
    cs=[];state=[alloc() for _ in range(B)];cs.extend(fixed(i,0,2) for i in state)
    for k,w in enumerate(ws):
        carry=alloc();cs.append(fixed(carry,0,2));new=[]
        for j in range(B):
            s=alloc();co=alloc();new.append(s)
            if w&(1<<j):cs.append(rule((state[j],k,carry,s,co),2,lambda a:sum(a[:-2])==a[-2]+2*a[-1]))
            else:cs.append(rule((state[j],carry,s,co),2,lambda a:sum(a[:-2])==a[-2]+2*a[-1]))
            carry=co
        cs.append(fixed(carry,0,2));state=new
    cs.extend(fixed(i,(t>>j)&1,2) for j,i in enumerate(state))
    return n,cs
def parity_case(v,positive):
    # Cycle plus disjoint matching; each edge appears exactly twice, so
    # XOR of all equations has left side zero. Flipping one RHS is impossible.
    edges=[(i,(i+1)%v) for i in range(v)]+[(i,i+v//2) for i in range(v//2)]
    adj=[[] for i in range(v)];w=[R.randrange(2) for _ in edges]
    for i,(a,b) in enumerate(edges):adj[a].append(i);adj[b].append(i)
    cs=[]
    for i,vs in enumerate(adj):
        b=(sum(w[j] for j in vs)+(not positive and i==0))%2
        cs.append(rule(vs,2,lambda a,b=b:sum(a)%2==b))
    return len(edges),cs
if __name__=='__main__':
    for n,k,d in [(300,3,4.25),(500,3,4.25),(800,3,4.25),(400,4,9.5)]:
        run('SAT',f'{n} vars / {k} literals',n,2,sat(n,k,d),1,'planted')
    for g,r,p in [(33,32,False),(64,63,False),(80,80,True)]:
        n,cs=match_case(g,r,p);run('Matching',f'{g}/{r}',n,2,cs,int(p),'Hall or planted')
    for n,mode in [(64,'path'),(100,'path'),(100,'cut'),(55,'2-cut')]:
        run('Hamiltonian',f'{n}/{mode}',n,n,path_case(n,mode),int(mode=='path'),'planted path or separator bound')
    for m in (32,40,44):
        ws=[R.randrange(10**12,10**13) for _ in range(m)];t=sum(x for x in ws if R.randrange(2))
        n,cs=sum_case(ws,t);run('Subset sum',f'{m}/13-digit',n,2,cs,1,'planted')
    ws=[257*R.randrange(10**9,10**10)+1 for _ in range(64)];t=(sum(ws)//514)*257+128
    n,cs=sum_case(ws,t);run('Subset sum','64/modular obstruction',n,2,cs,0,'cardinality mod 257 >64')
    for v,p in [(500,True),(2000,False)]:
        n,cs=parity_case(v,p);run('Parity',f'{n} variables',n,2,cs,int(p),'planted or xor all equations')
    for k in (30,32):
        w=[int(R.random()<.5) for i in range(k*k)]
        units=[[k*i+j for j in range(k)] for i in range(k)]+[[k*i+j for i in range(k)] for j in range(k)]
        cs=[RunConstraint(tuple(u),runs([w[v] for v in u])) for u in units]
        run('Nonogram',f'{k}x{k}',k*k,2,cs,1,'planted')
    print('level2',len(rows),sum(x['status']!='budget' for x in rows))
