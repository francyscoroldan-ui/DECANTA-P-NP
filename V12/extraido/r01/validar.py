from arbol import *
from random import Random
from pathlib import Path
import json
R=Random(20261205);HERE=Path(__file__).parent
def brute(n,q,cs):
    return sum(all(tuple(w[v] for v in vs) in rows for vs,rows in cs) for w in product(range(q),repeat=n))
def verify(n,q,cs,cap=4):
    val,w,st=solve(n,q,cs,cap)
    true=brute(n,q,cs)
    if val is not None:
        assert val==true,(n,q,cs,val,true,st)
        if val:assert w is not None and all(tuple(w[v] for v in vs) in rows for vs,rows in cs)
        else:assert w is None
    return st, val
rows=[];stats=Counter()
# Generated arbitrary relations, including empty, duplicate rows, empty scopes and unused variables.
for j in range(1200):
    n=R.randint(0,8);q=2+(j%3==0);cs=[]
    for _ in range(R.randrange(1,10)):
        vs=tuple(R.sample(range(n),R.randint(0,min(n,4))))
        rr=[r for r in product(range(q),repeat=len(vs)) if R.random()<.55]
        if rr and R.random()<.25:rr.append(rr[0])
        cs.append((vs,rr))
    st,val=verify(n,q,cs,cap=3);stats[st['status']]+=1
    if val is not None:stats['sat' if val else 'unsat']+=1
    if st.get('repair_size',0)>0 and val is not None:stats['positive_repair']+=1
rows.append(dict(family='random',trials=1200,**stats));print(rows[-1],flush=True)
# Independently generated connected alpha-acyclic scopes with hyperedges of variable arity.
# Every appended hyperedge has a subset of one earlier scope and fresh variables; therefore a join tree exists.
for j in range(400):
    q=2+(j%2==0);n=0;cs=[]
    for _ in range(R.randint(1,5)):
        if cs:
            old=R.choice(cs)[0];common=R.sample(list(old),R.randint(1,len(old))) if old else []
        else:common=[]
        fresh=min(8-n,R.randint(0,2) if common else R.randint(1,3));vs=tuple(common+list(range(n,n+fresh)));n+=fresh
        rr=[r for r in product(range(q),repeat=len(vs)) if R.random()<.6]
        if not rr:rr=[tuple(0 for _ in vs)]
        cs.append((vs,rr))
    R.shuffle(cs);st,val=verify(n,q,cs,cap=0);assert val is not None and st['deficit']==0
rows.append(dict(family='tree_random',trials=400,exact=400));print(rows[-1],flush=True)
# Independently brute-force weighted forest recognition on small graphs by all spanning trees (including zero edges).
from itertools import combinations
for j in range(100):
    n=R.randint(1,6);m=R.randint(1,5);cs=[(tuple(R.sample(range(n),R.randint(1,n))),((0,)*0,)) for _ in range(m)]
    # Forest recognition depends only on scopes; use dummy rows for recognition.
    info=forest(n,cs);es=list(combinations(range(m),2));best=-1
    for edges in combinations(es,m-1):
        par=list(range(m))
        def root(i):
            while i!=par[i]:i=par[i]
            return i
        ok=True;w=0
        for i,k in edges:
            a,b=root(i),root(k)
            if a==b:ok=False;break
            par[a]=b;w+=len(set(cs[i][0])&set(cs[k][0]))
        if ok:best=max(best,w)
    assert info['weight']==best,(cs,best,info)
rows.append(dict(family='forest_oracle',trials=100,exact=100))
# Failure family archived in V11: exactly-one triples, linked by equality of first bits.
eq=((0,0),(1,1));one=((1,0,0),(0,1,0),(0,0,1))
for m in (8,16,32,64,128,512,2048,8192):
    n=3*m;cs=[((3*i,3*i+1,3*i+2),one) for i in range(m)]+[((3*i,3*(i+1)),eq) for i in range(m-1)]
    count,w,st=solve(n,2,cs,cap=0);assert count==(1<<m)+1 and st['repair_size']==0
    rows.append(dict(family='v11_exactly_one_chain',n=n,solution_count_bits=count.bit_length(),**st))
    cs.extend([((0,),((0,),)),((3*(m-1),),((1,),))])
    count,w,st=solve(n,2,cs,cap=0);assert count==0 and st['repair_size']==0
    rows.append(dict(family='v11_exactly_one_chain_NO',n=n,**st))
    print('chain',n,'SAT and UNSAT exact',round(st['seconds'],5),flush=True)
# Cycles of parities: pairwise consistent despite a global contradiction; one repair variable suffices.
neq=((0,1),(1,0))
for n in (3,8,32,128,512,2048):
    cs=[((i,(i+1)%n),eq) for i in range(n)]
    for negative in (False,True):
        c=cs[:-1]+[(cs[-1][0],neq if negative else eq)]
        count,w,st=solve(n,2,c,cap=1);assert count==(0 if negative else 2) and st['repair_size']==1
        rows.append(dict(family='cycle',n=n,negative=negative,count=count,**st))
# Dense complete graph as adverse case: this route must not pretend to be universal.
cs=[((i,j),eq) for i,j in combinations(range(12),2)]
count,w,st=solve(12,2,cs,cap=2);assert count is None
rows.append(dict(family='dense_limit',n=12,known_count=2,**st))
(HERE/'resultados.json').write_text(json.dumps(rows,indent=2))
print('completed',len(rows),'result groups',flush=True)
