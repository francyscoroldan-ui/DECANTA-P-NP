"""Reproducible benchmark. No solutions from references are passed to DECANTA."""
import json,sys,random,math,statistics
from itertools import combinations,product,permutations
from pathlib import Path
from time import perf_counter
from decanta import *
from adaptativo import *
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix
import numpy as np
R=random.Random(20261204)
ROOT=Path(__file__).resolve().parent
K=Knowledge()
results={'seed':20261204,'budget_s':3,'node_cap':200000,'cases':[]}
def trial(family,label,n,q,cs,expected,limit=1,oracle='constructed',target=None,knowledge=K):
    v=solve(n,q,cs,limit,knowledge,seconds=3)
    if v['status']!='budget':
        assert v['count']==expected,(family,label,v['count'],expected)
        if target is not None:assert v['witness']==target
        if v['count']:assert verify(v['witness'],cs,n,q)
    row=dict(family=family,label=label,n=n,q=q,constraints=len(cs),expected=expected,oracle=oracle,**v)
    results['cases'].append(row)
    if v['status']=='budget':print('BUDGET',family,label,flush=True)
    return v

def boolean_oracle(n,cs):
    # Independent mathematical formulation: 0/1 variables, forbid each
    # disallowed local tuple by one linear inequality.
    rows=[];lo=[]
    for c in cs:
        for a in product(range(2),repeat=len(c.vs)):
            if a not in c.allowed:
                rows.append({v:1-2*x for v,x in zip(c.vs,a)})
                lo.append(1-sum(a))
    A=lil_matrix((len(rows),n))
    for i,row in enumerate(rows):
        for j,v in row.items():A[i,j]=v
    out=milp(np.zeros(n),integrality=np.ones(n),bounds=Bounds(np.zeros(n),np.ones(n)),
             constraints=LinearConstraint(A.tocsr(),lo,np.inf),options={'time_limit':10})
    if out.status==2:return 0
    if out.status==0:
        assert verify([round(x) for x in out.x],cs,n,2)
        return 1
    return None

def coloring_oracle(n,edges,q):
    # One-hot vertex variables; adjacent vertices cannot share a color.
    A=lil_matrix((n+q*len(edges),n*q));lo=np.zeros(A.shape[0]);hi=np.ones(A.shape[0])
    for i in range(n):
        A[i,i*q:(i+1)*q]=1;lo[i]=1
    r=n
    for i,j in edges:
        for k in range(q):
            A[r,i*q+k]=A[r,j*q+k]=1;r+=1
    out=milp(np.zeros(n*q),integrality=np.ones(n*q),bounds=Bounds(np.zeros(n*q),np.ones(n*q)),
             constraints=LinearConstraint(A.tocsr(),lo,hi),options={'time_limit':10})
    return 1 if out.status==0 else 0 if out.status==2 else None

def alldiff_edges(units,q):
    return [neq(i,j,q) for i,j in sorted({p for unit in units for p in combinations(sorted(unit),2)})]

def sudoku_cases():
    base=alldiff_edges([[9*i+j for j in range(9)] for i in range(9)]+[[9*i+j for i in range(9)] for j in range(9)]+[[9*(i+di)+j+dj for di in range(3) for dj in range(3)] for i in range(0,9,3) for j in range(0,9,3)],9)
    data=json.load(open(ROOT/'sudokus.json'))
    for family,rows in data.items():
        for i,row in enumerate(rows):
            p=row['puzzle'];s=row['solution'];cs=base+[fixed(j,int(c)-1,9) for j,c in enumerate(p) if c not in '.0']
            trial(family,str(i),81,9,cs,1,2,'previous independent solver (unique)',[int(c)-1 for c in s])
    print('Sudoku done',flush=True)

def small():
    oracle_cases=0
    for i in range(250):
        n=R.randint(1,7);q=R.randint(2,3);cs=[]
        for j in range(R.randint(0,12)):
            vs=tuple(R.sample(range(n),R.randint(1,min(n,3))))
            a=tuple(t for t in product(range(q),repeat=len(vs)) if R.random()<.62)
            cs.append(Constraint(vs,a))
        expected=sum(verify(a,cs,n,q) for a in product(range(q),repeat=n))
        v=solve(n,q,cs,q**n+1,K,seconds=3)
        assert v['status']=='exact' and v['count']==expected,(i,expected,v)
        oracle_cases+=1
    results['small_oracle_cases']=oracle_cases
    for q in range(2,7):
        for j in range(100):
            masks=[R.randrange(1,1<<q) for _ in range(q)]
            ps=[p for p in permutations(range(q)) if all(m&(1<<v) for m,v in zip(masks,p))]
            e=tuple(sum(1<<v for v in set(p[i] for p in ps)) for i in range(q)) if ps else None
            assert matching(masks,q)==e
    results['matching_oracle_cases']=500
    print('750 exhaustive checks done',flush=True)

def sat():
    for n in (30,60,100):
        for mode in ('planted','random','overconstrained'):
            for rep in range(2):
                a=[R.randrange(2) for _ in range(n)];cs=[]
                for j in range(round(n*(4.25 if mode!='overconstrained' else 6))):
                    vs=R.sample(range(n),3);s=[R.randrange(2) for _ in vs]
                    if mode=='planted' and all(a[v]!=x for v,x in zip(vs,s)):s[0]=a[vs[0]]
                    cs.append(clause(vs,s))
                e=1 if mode=='planted' else boolean_oracle(n,cs)
                if e is not None:trial('3-SAT',f'{n}/{mode}/{rep}',n,2,cs,e,oracle='planted witness' if mode=='planted' else 'HiGHS MILP')
                else:results.setdefault('oracle_timeouts',[]).append(['3-SAT',n,mode,rep])
    print('SAT done',flush=True)

def graph():
    for n in (20,40,70):
        for mode in ('planted','random','K4'):
            a=[R.randrange(3) for _ in range(n)]
            edges=[(i,j) for i,j in combinations(range(n),2) if R.random()<(7/n) and (mode!='planted' or a[i]!=a[j])]
            if mode=='K4':edges=sorted(set(edges)|set(combinations(range(4),2)))
            e=1 if mode=='planted' else 0 if mode=='K4' else coloring_oracle(n,edges,3)
            if e is not None:trial('Coloreo 3',f'{n}/{mode}',n,3,[neq(i,j,3) for i,j in edges],e,oracle='planted' if mode=='planted' else 'K4' if mode=='K4' else 'HiGHS MILP')
            else:results.setdefault('oracle_timeouts',[]).append(['Coloreo 3',n,mode])
    print('Graph done',flush=True)

def exactcover():
    for n in (30,60,100):
        for mode in ('planted','random','dense'):
            a=[int(R.random()<.33) for _ in range(n)];cs=[]
            while len(cs)<int(n*(1.8 if mode!='dense' else 3.5)):
                vs=R.sample(range(n),3)
                if mode=='planted' and sum(a[v] for v in vs)!=1:continue
                cs.append(one(vs))
            e=1 if mode=='planted' else boolean_oracle(n,cs)
            if e is not None:trial('Cobertura exacta',f'{n}/{mode}',n,2,cs,e,oracle='planted' if mode=='planted' else 'HiGHS MILP')
            else:results.setdefault('oracle_timeouts',[]).append(['Cobertura',n,mode])
    print('Cover done',flush=True)

def latin():
    for q in (5,7,10):
        n=q*q;row=R.sample(range(q),q);col=R.sample(range(q),q);sym=R.sample(range(q),q)
        w=[sym[(row[i]+col[j])%q] for i in range(q) for j in range(q)]
        base=alldiff_edges([[q*i+j for j in range(q)] for i in range(q)]+[[q*i+j for i in range(q)] for j in range(q)],q)
        for density in (.2,.5,.8):
            cs=base+[fixed(i,w[i],q) for i in R.sample(range(n),int(n*density))]
            trial('Cuadrado latino',f'{q}/{density}',n,q,cs,1,oracle='planted Latin square')
        trial('Cuadrado latino',f'{q}/contradiction',n,q,base+[fixed(0,0,q),fixed(1,0,q)],0,oracle='duplicate in row')
    print('Latin done',flush=True)

def runs(a):
    return tuple(len(x) for x in ''.join(map(str,a)).split('0') if x)
def nonograms():
    for k in (8,12,15):
        for d in (.35,.6):
            w=[int(R.random()<d) for _ in range(k*k)]
            units=[[k*i+j for j in range(k)] for i in range(k)]+[[k*i+j for i in range(k)] for j in range(k)]
            clues=[runs([w[v] for v in u]) for u in units]
            # Compile all row patterns once by clue class; independent planted witness.
            patterns={}
            for a in product(range(2),repeat=k):patterns.setdefault(runs(a),[]).append(a)
            cs=[Constraint(tuple(u),tuple(patterns[c])) for u,c in zip(units,clues)]
            trial('Nonograma',f'{k}/{d}',k*k,2,cs,1,oracle='planted bitmap')
            # Force one all-empty row and a fully-filled column (direct contradiction).
            bad=cs.copy();bad[0]=Constraint(tuple(units[0]),((0,)*k,));bad[k]=Constraint(tuple(units[k]),((1,)*k,))
            trial('Nonograma',f'{k}/{d}/contradiction',k*k,2,bad,0,oracle='empty row vs full column')
    print('Nonogram done',flush=True)

def hamilton():
    for n in (8,12,16,22):
        for mode in ('path','disconnected','random'):
            edges=set()
            for i,j in combinations(range(n),2):
                if R.random()<2.5/n and (mode!='disconnected' or (i<n//2)==(j<n//2)):edges.update([(i,j),(j,i)])
            if mode=='path':
                path=R.sample(range(n),n)
                for i,j in zip(path,path[1:]):edges.update([(i,j),(j,i)])
            if mode=='random':
                if n>16:continue
                # Independent subset DP: reachable final vertices per visited mask.
                dp=[0]*(1<<n);neighbors=[sum(1<<j for j in range(n) if (i,j) in edges) for i in range(n)]
                for i in range(n):dp[1<<i]=1<<i
                for mask in range(1,1<<n):
                    for v in values(dp[mask]):
                        for j in values(neighbors[v]&~mask):dp[mask|(1<<j)]|=1<<j
                e=int(bool(dp[-1]))
            else:e=int(mode=='path')
            cs=alldiff_edges([list(range(n))],n)+[Constraint((i,i+1),tuple(sorted(edges))) for i in range(n-1)]
            trial('Camino hamiltoniano',f'{n}/{mode}',n,n,cs,e,oracle='subset DP' if mode=='random' else 'planted path or disconnected graph')
    print('Hamilton done',flush=True)

def subset():
    for count in (10,16,22):
        for mode in ('planted','random','parity'):
            weights=[R.randint(3,70)*(2 if mode=='parity' else 1) for _ in range(count)]
            target=sum(w for w in weights if R.random()<.5) if mode=='planted' else R.randrange(sum(weights)+1)
            if mode=='parity':target|=1
            reach=1
            for w in weights:reach|=reach<<w
            e=int(bool(reach&(1<<target)))
            # Ripple-carry binary adders, each gate an extensional CSP table.
            B=sum(weights).bit_length();n=count
            def alloc():
                nonlocal n
                i=n;n+=1;return i
            cs=[];state=[alloc() for _ in range(B)];cs.extend(fixed(i,0,2) for i in state)
            for k,w in enumerate(weights):
                carry=alloc();cs.append(fixed(carry,0,2));new=[]
                for j in range(B):
                    s=alloc();co=alloc();new.append(s)
                    if w&(1<<j):cs.append(rule((state[j],k,carry,s,co),2,lambda a:a[0]+a[1]+a[2]==a[3]+2*a[4]))
                    else:cs.append(rule((state[j],carry,s,co),2,lambda a:a[0]+a[1]==a[2]+2*a[3]))
                    carry=co
                cs.append(fixed(carry,0,2));state=new
            cs.extend(fixed(i,(target>>j)&1,2) for j,i in enumerate(state))
            trial('Suma de subconjuntos',f'{count}/{mode}',n,2,cs,e,oracle='integer bitset subset DP')
    print('Subset done',flush=True)

def repeat_control():
    n=150;q=3;cs=[neq(i,j,q) for b in range(0,n,3) for i,j in combinations(range(b,b+3),2)]
    expected=6**50
    # Exactly count all solutions by factoring, without listing them.
    k=Knowledge();a=trial('Control de factorización','50 triangles',n,q,cs,expected,expected+1,'6**50',knowledge=k)
    b=trial('Control de factorización','50 triangles repeated',n,q,cs,expected,expected+1,'6**50',knowledge=k)
    results['control_cache']={'cold':a,'warm':b}

if __name__=='__main__':
    small();sudoku_cases();sat();graph();exactcover();latin();nonograms();hamilton();subset();repeat_control()
    results['knowledge']={'table_templates':len(K.tables),'matching_entries':len(K.matches),'component_entries':len(K.components)}
    json.dump(results,open(ROOT/'resultados.json','w'),indent=2)
    print('done',len(results['cases']))
