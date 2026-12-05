"""Checks of the historical GF(2), block, filter and arithmetic assertions."""
import sys,json,itertools,random,collections
from pathlib import Path
from time import perf_counter
from functools import reduce
from math import gcd
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'decanta_v10'))
from sindrome import Syndrome
from polinomios import *
from bloques import solve_blocks
from residual import Budget
res={};N=0
# All 4096 binary 3x4 matrices and all 8 RHS (32,768 systems); actual diagrams for one order.
for rows in itertools.product(range(16),repeat=3):
    for b in range(8):
        eqs=tuple((a,b>>j&1) for j,a in enumerate(rows))
        valid=[x for x in range(16) if all((x&a).bit_count()%2==z for a,z in eqs)]
        Q=Syndrome(4,(),eqs)
        c,w=Q.query(count=True);assert c==len(valid)
        if c:
            # Independent enumeration of languages and comparison with actual widths.
            for i in range(4):
                langs=collections.defaultdict(set)
                for x in valid:langs[x&((1<<i)-1)].add(x>>i)
                assert len(Q.layers[i])==len(set(map(frozenset,langs.values())))
        else:assert Q.root<0
        N+=1
res['syndrome_systems']=N
print('syndrome',N,flush=True)
# Nonlinear block convolution: 2000 arbitrary systems over disjoint 2- or 3-bit blocks.
R=random.Random(777)
for _ in range(2000):
    n=R.randrange(0,9);eqs=[]
    allowed=[0]+[m for m in range(1,1<<n) if len({i//3 for i in bitids(m)})==1]
    for j in range(R.randrange(1,7)):eqs.append(frozenset(R.sample(allowed,R.randrange(min(len(allowed),8)+1))))
    expected=sum(all(not evalp(p,x) for p in eqs) for x in range(1<<n))
    (a,w),st=solve_blocks(n,eqs,range(n),perf_counter()+2)
    assert a==expected
    if a:assert not any(evalp(p,w) for p in eqs)
res['nonlinear_block_systems']=2000
print('blocks',2000,flush=True)
# CRT count; find a short interval in which density ordering is strictly worse.
def allowed(l,N):return {a for a in range(l) if ((a*a-N)%l) in {x*x%l for x in range(l)}}
ncheck=0
for l in (3,5,7,11,13,17,19,23,29,31,37):
    for N in range(1,l):
        s=allowed(l,N);chi=1 if N in {x*x%l for x in range(1,l)} else -1
        assert len(s)==(l+chi)//2
        ncheck+=1
res['modular_cardinality_checks']=ncheck
found=None
for N in (15,21,33,35,39,55,65,77,85,91):
    for a,b in itertools.permutations((3,5,7,11),2):
        if gcd(N,a*b)!=1:continue
        A,B=allowed(a,N),allowed(b,N)
        if len(A)*b>=len(B)*a:continue # a lower global density
        for start in range(0,40):
            I=range(start,start+5)
            ca=sum(x%a in A for x in I);cb=sum(x%b in B for x in I)
            if ca>cb:
                found=dict(N=N,first=a,second=b,global_densities=[len(A)/a,len(B)/b],interval=list(I),
                           survivors_a=ca,survivors_b=cb,work_a_then_b=len(I)+ca,work_b_then_a=len(I)+cb)
                break
        if found:break
    if found:break
res['density_order_counterexample_outside_theorem']=found
# Unsatisfiable pigeonhole cases; exact contradiction by pigeonhole principle.
# Exactly one hole per pigeon (sum parity=1 plus pairwise exclusions); at most one pigeon per hole.
rows=[]
for h in range(2,8):
    n=h*(h+1);ps=[]
    for p in range(h+1):
        vs=[1<<(p*h+j) for j in range(h)]
        ps.append(frozenset([0]+vs))
        ps.extend(frozenset((x|y,)) for x,y in itertools.combinations(vs,2))
    for j in range(h):
        vs=[1<<(p*h+j) for p in range(h+1)]
        ps.extend(frozenset((x|y,)) for x,y in itertools.combinations(vs,2))
    t=perf_counter();derived,proof,st=lift(ps,range(n),d=3,cap=100000)
    rows.append(dict(holes=h,pigeons=h+1,n=n,eqs=len(ps),one_round_degree3_contradiction=proof is not None,
                     derived_affine=len(derived),seconds=perf_counter()-t,**st))
    print('pigeonhole',h,proof is not None,len(derived),flush=True)
res['pigeonhole_degree3']=rows
(HERE/'historico_resultados.json').write_text(json.dumps(res,indent=2))
