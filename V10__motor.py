"""DECANTA V9: exact functional substitution, proof lift, block-syndrome and V8 fallback."""
from polinomios import *
from bloques import solve_blocks,NotApplicable
from hibrido import solve as v8
from time import perf_counter
from collections import Counter

def dense(p,ids):return frozenset(sum(1<<ids[i] for i in bitids(m)) for m in p)
def solve(n,tables=(),xors=(),eqs=None,seconds=4,term_cap=2500,degree_cap=12,lift_on=True,algebra=True,batch=True):
    start=perf_counter();deadline=start+seconds
    src=tuple(from_system(tables,xors) if eqs is None else eqs)
    stats={}
    try:
        if algebra:
            active,res,defs,stats=eliminate(n,src,deadline,term_cap,degree_cap,enable_lift=lift_on,batch=batch)
        else:
            active=set(range(n));res=normalize(src);defs=[]
            stats=dict(initial_eqs=len(res),removed=0,residual_vars=n,residual_eqs=len(res),residual_terms=sum(map(len,res)))
        if not res:
            a=1<<len(active);w=0;route='functional'
        else:
            try:
                (a,w),b=solve_blocks(n,res,active,deadline)
                stats['blocks']=b;route='nonlinear_syndrome'
            except (NotApplicable,Budget):
                # Convert bounded local support to V8 tables/affine constraints.
                ids={v:j for j,v in enumerate(sorted(active))};t=[];e=[];wide=False
                for p in res:
                    pp=dense(p,ids);vs=tuple(bitids(support(pp)))
                    if deg(pp)<=1:e.append((support(pp),int(0 in pp)))
                    elif len(vs)<=10:
                        rows=tuple(a for a in product((0,1),repeat=len(vs)) if not evalp(pp,sum(x<<v for x,v in zip(a,vs))))
                        t.append((vs,rows))
                    else:wide=True;break
                rem=deadline-perf_counter()
                if rem<=0:raise Budget('no time after algebra')
                if not wide:
                    (a,ww),s=v8(len(active),2,t,e,cap=100000,seconds=rem)
                    w=sum(x<<v for x,v in zip(ww,sorted(active))) if a else None
                    stats['v8']=s;route='v8_residual'
                else:
                    # Exact conditioning over residual polynomials; cap time/calls.
                    calls=0;cache={}
                    def search(vs,ps):
                        nonlocal calls
                        calls+=1
                        if perf_counter()>deadline or calls>100000:raise Budget('polynomial search')
                        try:ps=normalize(ps)
                        except Contradiction:return 0,None
                        if not ps:return 1<<len(vs),0
                        used=0;inc=Counter()
                        for p in ps:
                            m=support(p);used|=m
                            inc.update(bitids(m))
                        free=tuple(v for v in vs if not used>>v&1)
                        if free:
                            a,w=search(tuple(v for v in vs if used>>v&1),ps)
                            return a<<len(free),w
                        key=(vs,ps)
                        if key in cache:return cache[key]
                        # Try exact local block compression again after conditioning.
                        try:
                            z,_=solve_blocks(n,ps,vs,deadline,state_cap=10000)
                            cache[key]=z;return z
                        except NotApplicable:pass
                        u=max(vs,key=lambda x:(inc[x],-x));tail=tuple(v for v in vs if v!=u)
                        a,w=search(tail,tuple(condition(p,u,0) for p in ps))
                        b,z=search(tail,tuple(condition(p,u,1) for p in ps))
                        ans=(a+b,w if a else (z|1<<u if b else None))
                        cache[key]=ans;return ans
                    a,w=search(tuple(sorted(active)),res);stats['search_calls']=calls;route='polynomial_search'
        if a:
            w=rebuild(w,defs)
            assert all(not evalp(p,w) for p in src)
            witness=tuple(w>>i&1 for i in range(n))
        else:witness=None
        return (a,witness),dict(status='ok',route=route,seconds=perf_counter()-start,**stats)
    except Contradiction:return (0,None),dict(status='ok',route='contradiction',seconds=perf_counter()-start)
