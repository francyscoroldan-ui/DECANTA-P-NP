"""Exact quadratic character sums over GF(2), including constructive count.
A pair elimination is a change of coordinates, not a sample-based rule.
"""
from polinomios import bitids,evalp,deg,Budget
from time import perf_counter

def encode(n,p):
    A=[0]*n;l=0;c=0
    for m in p:
        k=m.bit_count()
        if k==2:
            i,j=bitids(m);A[i]|=1<<j;A[j]|=1<<i
        elif k==1:l^=m
        elif k==0:c^=1
        else:raise ValueError('not quadratic')
    return A,l,c

def signed(n,p,trace=False):
    A,l,c=encode(n,p);active=(1<<n)-1;d=0;steps=[]
    while active:
        i=None
        for v in bitids(active):
            z=A[v]&active
            if z:i=v;j=(z&-z).bit_length()-1;break
        if i is None:break
        bi=1<<i;bj=1<<j;active^=bi|bj
        L=A[i]&active;M=A[j]&active
        lc=(l>>i)&1;mc=(l>>j)&1
        # q=xy+xL+yM+R = (x+M)(y+L)+(R+LM).
        l^=L&M
        if lc:l^=M
        if mc:l^=L
        c^=lc&mc
        for v in bitids(L|M):
            t=(M if L>>v&1 else 0)^(L if M>>v&1 else 0)
            A[v]^=t
        if trace:steps.append((i,j,L,lc,M,mc))
        d+=1
    free=active.bit_count()
    value=0 if l&active else (-1 if c else 1)<<(free+d)
    return value,dict(pairs=d,rank=2*d,remaining=free,linear_remaining=(l&active).bit_count(),constant=c),((steps,active,l&active,c) if trace else None)

def one(n,p):
    s,st,tr=signed(n,p,True);a=((1<<n)+s)//2
    if not a:return 0,None,st
    steps,active,linear,c=tr
    # Solve c + linear residual + XOR of transformed pair products = 0.
    bits=0;want=c
    if want and linear:
        bits|=linear&-linear;want=0
    # If no linear term, use a transformed pair to correct parity.
    for k,(i,j,L,lc,M,mc) in reversed(list(enumerate(steps))):
        z=want if k==0 else 0
        x=z^(((M&bits).bit_count()&1)^mc);y=z^(((L&bits).bit_count()&1)^lc)
        if x:bits|=1<<i
        if y:bits|=1<<j
    assert not evalp(p,bits)
    return a,tuple(bits>>i&1 for i in range(n)),st

def compact_system(ps):
    """Equivalent row basis independent of variable assignments; preserve constants."""
    basis={}
    for p in ps:
        while p:
            key=max(p)
            if key not in basis:basis[key]=p;break
            p^=basis[key]
    return tuple(basis.values())

def count(n,ps,seconds=10,max_equations=10):
    start=perf_counter();ps=compact_system(ps);m=len(ps)
    if m>max_equations:raise Budget('quadratic equation-rank cap')
    if not m:return 1<<n,dict(equations=0,characters=1,seconds=perf_counter()-start)
    z=0;q=frozenset();old=0;maxrank=0
    for i in range(1<<m):
        if perf_counter()-start>seconds:raise Budget('character budget')
        g=i^(i>>1)
        if i:q^=ps[(g^old).bit_length()-1]
        old=g
        s,st,_=signed(n,q);z+=s;maxrank=max(maxrank,st['rank'])
    assert z%(1<<m)==0
    return z>>m,dict(equations=m,characters=1<<m,max_quadratic_rank=maxrank,seconds=perf_counter()-start)

def system(n,ps,seconds=10,max_equations=10):
    """Count and reconstruct via self-reduction, including unsat."""
    from polinomios import condition
    t=perf_counter();a,st=count(n,ps,seconds,max_equations)
    if not a:return a,None,st
    eqs=tuple(ps);w=[0]*n
    for i in range(n):
        p0=tuple(condition(p,i,0) for p in eqs)
        remaining=seconds-(perf_counter()-t)
        if remaining<=0:raise Budget('quadratic reconstruction time')
        c,_=count(n,p0,remaining,max_equations)
        if c:eqs=p0
        else:w[i]=1;eqs=tuple(condition(p,i,1) for p in eqs)
    assert all(not evalp(p,sum(x<<i for i,x in enumerate(w))) for p in ps)
    st['total_seconds']=perf_counter()-t;st['queries']=n+1
    return a,tuple(w),st
