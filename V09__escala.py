from motor import solve
from polinomios import *
from bloques import solve_blocks
from random import Random
from pathlib import Path
from time import perf_counter,perf_counter_ns
from statistics import median
from itertools import product
from math import prod
import json,sys
sys.set_int_max_str_digits(0)
HERE=Path(__file__).parent;R=Random(20261205);out=[]
def save(r):
    out.append(r);(HERE/'resultados_escala.json').write_text(json.dumps(out));print(r['family'],r['n'],r.get('route'),r.get('status'),round(r.get('seconds',0),4),flush=True)
def trial(f,n,ps,e,**kw):
    t=perf_counter()
    try:
        (a,w),s=solve(n,eqs=ps,**kw)
        assert a==e,(f,n,a,e)
        assert not a or all(not evalp(p,sum(v<<i for i,v in enumerate(w))) for p in ps)
        return dict(family=f,n=n,answer_bits=a.bit_length(),initial_equations=len(ps),**s)
    except Budget:return dict(family=f,n=n,status='budget',seconds=perf_counter()-t)
def walsh(coeff,ks,rhs,m):
    s=0
    for h in range(1<<m):
        z=prod((1<<k)-2 if (c&h).bit_count()&1 else 1<<k for c,k in zip(coeff,ks))
        s+= -z if (rhs&h).bit_count()&1 else z
    assert s%(1<<m)==0
    return s>>m
def monomial_system(coeff,ks,rhs,m):
    eqs=[{0} if rhs>>j&1 else set() for j in range(m)];i=0
    for c,k in zip(coeff,ks):
        a=((1<<k)-1)<<i;i+=k
        for j in bitids(c):eqs[j].add(a)
    return i,tuple(frozenset(p) for p in eqs)
# Global nonlinear XOR: analytical count, one bit of state at every cut.
for k in (16,64,256,1024,4096,8192):
    n,p=monomial_system([1]*k,[2]*k,1,1);x=(4**k-2**k)//2
    row=trial('global_xor_of_AND',n,p,x,seconds=12)
    save(row)
# Multiple parity of monomials, independent Walsh-character formula.
for k,m in ((32,2),(64,4),(128,6),(256,8),(1024,8)):
    coeff=[R.randrange(1,1<<m) for _ in range(k)]
    ks=[R.randint(2,5) for _ in range(k)];rhs=R.randrange(1<<m);n,p=monomial_system(coeff,ks,rhs,m)
    x=walsh(coeff,ks,rhs,m);row=trial('mixed_nonlinear_blocks',n,p,x,seconds=12);row.update(equations=m)
    save(row)
# Single enormous monomials: no enumeration, even though degree is n.
for n in (32,256,2048,16384):
    for b in (0,1):
        p=P((1<<n)-1)^(ONE if b else ZERO)
        save(trial('single_monomial_'+str(b),n,(p,),1 if b else (1<<n)-1,seconds=12))
# Connected functional circuits: outputs uniquely determined by free inputs.
# z_i=x_i*y_i, w_i=z_i XOR w_(i-1); include equal-output circuit.
# Each independent x,y allowed; all auxiliary variables have unique extension.
for k in (8,32,128,256,512):
    n=4*k;ps=[]
    for i in range(k):
        x,y,z,w=(4*i+j for j in range(4));ps.append(var(z)^P((1<<x)|(1<<y)))
        ps.append(var(w)^var(z)^(var(4*(i-1)+3) if i else ZERO))
    ps.append(var(n-1)^ONE)
    expected=(4**k-2**k)//2
    row=trial('functional_circuit',n,tuple(ps),expected,seconds=12);save(row)
# Nonlinear hull gap: output f(x,y)=(x,xy) has 3 outputs but rank 2.
# For rhs=0 two such blocks have three viable intermediate syndromes, bound4.
for b in range(4):
    p=(var(0)^var(2)^(ONE if b&1 else ZERO),P(3,12)^(ONE if b&2 else ZERO))
    expect=sum(all(not evalp(q,x) for q in p) for x in range(16))
    r=trial('nonlinear_hull_gap',4,p,expect,algebra=False);r['rhs']=b;save(r)
# Algebraic contradiction from multiplication closure vs raw row-span.
# Each equation is individually nonlinear; neither is a constant contradiction.
# f=x*y; g=x*z+1; h=y+z (x*y=0 yet x*z=1 with y=z).
# Use independent exhaustive oracle and polynomial proof replay.
p=(P(3),P(5,0),P(2,4));more,proof,st=lift(p,range(3),d=3)
assert proof is not None and not any(all(not evalp(q,x) for q in p) for x in range(8))
save(dict(family='lift_proof',n=3,status='ok',proof=proof,**st))
print('TOTAL',len(out),flush=True)
