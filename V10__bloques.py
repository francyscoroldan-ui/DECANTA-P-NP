"""Exact nonlinear block syndrome, extension of V8 rank quotient.
Each independent variable block contributes a vector over GF(2) to equations.
Local distributions are exact; affine hull is used only as a necessary filter.
"""
from polinomios import support,evalp
from residual import Budget,bitids
from sindrome import insert,contains
from itertools import product
from time import perf_counter

class NotApplicable(Exception):pass

def analyze(n,eqs,active):
    coeff={};rhs=0
    for j,p in enumerate(eqs):
        for m in p:
            if m:coeff[m]=coeff.get(m,0)|(1<<j)
            else:rhs|=1<<j
    parent={v:v for v in active}
    def find(v):
        while parent[v]!=v:parent[v]=parent[parent[v]];v=parent[v]
        return v
    for m in coeff:
        v=list(bitids(m));r=find(v[0])
        for z in v[1:]:parent[find(z)]=r
    groups={}
    for m,c in coeff.items():
        root=find((m&-m).bit_length()-1);groups.setdefault(root,[]).append((m,c))
    free=len(active)-len({v for m in coeff for v in bitids(m)})
    return groups,rhs,free

def local_distribution(block,local_cap):
    mask=0
    for m,c in block:mask|=m
    vs=tuple(bitids(mask));k=len(vs)
    if len(block)==1:
        # One nonconstant monomial contributes its coefficient vector iff all bits=1.
        m,c=block[0]
        return {0:((1<<k)-1,0),c:(1,m)},k
    if k>local_cap:raise NotApplicable('connected nonlinear block too large')
    # Exact enumeration of a small local relation, not global assignments.
    local=[(sum(1<<vs.index(i) for i in bitids(m)),c) for m,c in block]
    dist={}
    for x in range(1<<k):
        s=0
        for m,c in local:
            if m&x==m:s^=c
        if s in dist:dist[s]=(dist[s][0]+1,dist[s][1])
        else:dist[s]=(1,sum(1<<vs[i] for i in bitids(x)))
    assert sum(a for a,w in dist.values())==1<<k
    return dist,k

def solve_blocks(n,eqs,active,deadline,local_cap=12,state_cap=100000,exact_suffix=True):
    groups,rhs,free=analyze(n,eqs,active)
    blocks=[];maxlocal=0
    for g in groups.values():
        if perf_counter()>deadline:raise Budget('block preparation')
        d,k=local_distribution(g,local_cap);maxlocal=max(k,maxlocal);blocks.append(d)
    # Input 0 for each block always contributes 0; therefore its image span is a linear hull.
    assert all(0 in d for d in blocks)
    # Avoid giant intermediate state space: greedy order minimizes open equation support
    # approximately via fixed order by support vector. The bound below is computed exactly.
    if len(blocks)>1:
        def key(d):
            m=0
            for s in d:m|=s
            return ((m&-m).bit_length(),m.bit_count(),m)
        blocks.sort(key=key)
    N=len(blocks);suffix=[{}]*(N+1);b={};snap={}
    for i in range(N-1,-1,-1):
        changed=False
        for s in blocks[i]:changed=insert(b,s) or changed
        if changed:snap=b.copy()
        suffix[i]=snap
    total=len(suffix[0]);prefix={};dims=[0]
    for i,d in enumerate(blocks):
        for s in d:insert(prefix,s)
        dims.append(len(prefix)+len(suffix[i+1])-total)
    stats=dict(blocks=N,max_block_vars=maxlocal,free=free,rank=total,rank_cut=max(dims,default=0),peak=1,states=1,transitions=0)
    if not contains(suffix[0],rhs):return (0,None),stats
    # A small total rank bounds *all* exact suffix sets. Reuse unchanged
    # sets (the zero contribution is always available). This certifies that
    # every surviving state has a real completion, not merely a linear one.
    exact=None
    if exact_suffix and total<=10:
        exact=[None]*(N+1);exact[N]=frozenset((0,));work=0
        for i in range(N-1,-1,-1):
            if perf_counter()>deadline:raise Budget('exact suffix time')
            ss=exact[i+1];work+=len(ss)*len(blocks[i])
            if work>5000000:exact=None;break
            z=frozenset(x^y for x in ss for y in blocks[i])
            exact[i]=ss if z==ss else z
        stats['exact_suffix_work']=work
    # If all local output sets are vector subspaces, their Minkowski
    # sums are exactly the prefix/suffix spans, even for high total rank.
    all_images_linear=True
    for d in blocks:
        bb={}
        for x in d:insert(bb,x)
        if len(d)!=1<<len(bb):all_images_linear=False;break
    stats['all_images_subspaces']=all_images_linear
    stats['exact_minimal_by_block_order']=exact is not None or all_images_linear
    if exact is not None and rhs not in exact[0]:
        stats.update(peak=0,states=0)
        return (0,None),stats
    dp={rhs:(1,0)}
    for i,d in enumerate(blocks):
        if perf_counter()>deadline:raise Budget('block syndrome time')
        nd={}
        for s,(a,w) in dp.items():
            for z,(c,u) in d.items():
                r=s^z;stats['transitions']+=1
                if exact is not None:
                    if r not in exact[i+1]:continue
                elif not contains(suffix[i+1],r):continue
                if r in nd:nd[r]=(nd[r][0]+a*c,nd[r][1])
                else:nd[r]=(a*c,w|u)
        assert len(nd)<=1<<dims[i+1]
        if len(nd)>state_cap:raise Budget('block syndrome states')
        dp=nd;stats['peak']=max(stats['peak'],len(dp));stats['states']+=len(dp)
        if not dp:return (0,None),stats
    if 0 not in dp:return (0,None),stats
    c,w=dp[0];return (c<<free,w),stats
