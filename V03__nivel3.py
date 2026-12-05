"""Third tier, with more difficult/disguised structures. Fixed seed."""
import nivel2 as b
import json,random,math,os
from universal import *
from decanta import *
from itertools import product,combinations
from pathlib import Path
R=random.Random(20261207);b.R=R
ROOT=Path(__file__).resolve().parent;K=Knowledge();rows=[]
def run(f,label,n,q,cs,e,oracle):
    p=list(range(n));R.shuffle(p)
    cs=[Clause(tuple(p[v] for v in c.vs),c.signs) if isinstance(c,Clause) else RunConstraint(tuple(p[v] for v in c.vs),c.clue) if isinstance(c,RunConstraint) else Constraint(tuple(p[v] for v in c.vs),c.allowed) for c in cs];R.shuffle(cs)
    x=solve(n,q,cs,1,K,seconds=3)
    if x['status']!='budget':
        assert x['count']==e,(f,label,x)
        if e:assert verify_fast(x['witness'],cs,n,q)
    rows.append(dict(family=f,label=label,n=n,q=q,expected=e,oracle=oracle,**x))
    print(f,label,x['method'],x['status'],round(x['ms'],2),x['detail'],flush=True)
    json.dump(rows,open(ROOT/os.environ.get('DECANTA_N3_OUTPUT','resultados_nivel3.json'),'w'),indent=2)
def balanced(n,d):
    w=[R.randrange(2) for _ in range(n)];cs=[]
    for _ in range(round(d*n)):
        vs=tuple(R.sample(range(n),3))
        # Exactly one or two true literals, equal probability: no marginal
        # sign bias, and complementary witness also satisfies the formula.
        good=set(R.sample(range(3),R.choice([1,2])))
        signs=tuple(w[v] if j in good else 1-w[v] for j,v in enumerate(vs))
        cs.append(Clause(vs,signs))
    return cs
if __name__=='__main__':
    for n in (2000,5000):
        run('SAT',f'{n}/planted',n,2,b.sat(n,3,4.25),1,'planted')
    for n in (300,600):
        run('SAT',f'{n}/balanced planted',n,2,balanced(n,4.25),1,'balanced planted')
    for v,p in [(1000,False),(4000,True)]:
        n,orig=b.parity_case(v,p);cs=[]
        for c in orig:
            for a in product(range(2),repeat=len(c.vs)):
                if a not in c.allowed:cs.append(Clause(c.vs,tuple(1-x for x in a)))
        run('CNF affine',f'{n} vars / hidden XOR',n,2,cs,int(p),'planted or odd global parity')
    for g,r,p in [(300,299,False),(500,500,True)]:
        n,cs=b.match_case(g,r,p);run('Matching',f'{g}/{r}',n,2,cs,int(p),'Hall or planted')
    for n,mode in [(150,'path'),(200,'path'),(150,'2-cut')]:
        run('Hamiltonian',f'{n}/{mode}',n,n,b.path_case(n,mode),int(mode=='path'),'planted or separator')
    for m in (46,50):
        ws=[R.randrange(10**14,10**15) for _ in range(m)];t=sum(x for x in ws if R.randrange(2))
        n,cs=b.sum_case(ws,t);run('Subset sum',f'{m}/15-digit',n,2,cs,1,'planted')
    for k in (40,50):
        w=[R.randrange(2) for _ in range(k*k)]
        units=[[k*i+j for j in range(k)] for i in range(k)]+[[k*i+j for i in range(k)] for j in range(k)]
        cs=[RunConstraint(tuple(u),b.runs([w[v] for v in u])) for u in units]
        run('Nonogram',f'{k}x{k}',k*k,2,cs,1,'planted')
    print('level3',len(rows),sum(x['status']!='budget' for x in rows))
