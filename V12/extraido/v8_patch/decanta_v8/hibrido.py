"""Choose a representation using certified structural bounds, never sample scores."""
from residual import (Engine,table_normalize,affine_table,rref,Contradiction,
                      Budget,bitids,remap_mask,parity,verify,components)
from frontera import Frontier
from sindrome import Syndrome,bases,column_form
from time import perf_counter

def structural_order(n,tab,eqs):
    # Star edges for hyperedges: an inexpensive traversal candidate, not a width theorem.
    adj=[set() for _ in range(n)]
    for vs in [v for v,_ in tab]+[tuple(bitids(a)) for a,b in eqs if a]:
        if len(vs)>1:
            v=vs[0]
            for x in vs[1:]:adj[v].add(x);adj[x].add(v)
    todo=set(range(n));order=[]
    for root in sorted(range(n),key=lambda x:(len(adj[x]),x)):
        if root not in todo:continue
        stack=[root]
        while stack:
            v=stack.pop()
            if v not in todo:continue
            todo.remove(v);order.append(v)
            stack.extend(sorted(adj[v]&todo,key=lambda x:(len(adj[x]),x),reverse=True))
    return tuple(order)

def certificate(n,q,tab,eqs,order):
    inv={v:i for i,v in enumerate(order)};last=list(range(n))
    for vs,rows in tab:
        if not vs:continue
        ix=[inv[x] for x in vs];end=max(ix)
        for i in ix:last[i]=max(last[i],end)
    expire=[0]*(n+1);w=0;width=[0]
    for j in range(n):
        w-=expire[j]
        if last[j]>j:w+=1;expire[last[j]]+=1
        width.append(w)
    if eqs:
        col,b=column_form(n,eqs,order);_,d,_=bases(col)
    else:d=[0]*(n+1)
    bounds=[q**w*(1<<r) for w,r in zip(width,d)]
    return sum(bounds),max(bounds),max(width),max(d)

def project(n,tables,eqs):
    """Exact affine-only projection with a reconstruction certificate."""
    tab=[];e=list(eqs)
    for vs,rows in table_normalize(2,tables):
        a=affine_table(len(vs),rows)
        if a is None:tab.append((vs,rows))
        else:e.extend((sum(1<<vs[j] for j in bitids(m)),b) for m,b in a)
    e=list(rref(e))
    shared=sorted({v for vs,_ in tab for v in vs});pure=sorted(set(range(n))-set(shared))
    piv=[]
    for v in pure:
        j=next((i for i,(a,b) in enumerate(e) if a>>v&1),None)
        if j is None:continue
        a,b=e.pop(j);piv.append((v,a,b));e=[(c^a,d^b) if c>>v&1 else (c,d) for c,d in e]
    ids={v:i for i,v in enumerate(shared)}
    t=tuple((tuple(ids[v] for v in vs),rows) for vs,rows in tab)
    e=tuple((remap_mask(a,ids),b) for a,b in e)
    freedom=len(pure)-len(piv)
    def reconstruct(w):
        value=sum(x<<v for v,x in zip(shared,w))
        for v,a,b in reversed(piv):
            if parity(a&value)!=b:value|=1<<v
        return tuple(value>>i&1 for i in range(n))
    return len(shared),t,e,freedom,reconstruct,len(piv)

def solve(n,q,tables,xors=(),cap=250000,seconds=8):
    start=perf_counter();stats={};tables=tuple(tables);xors=tuple(xors)
    if xors and q!=2:raise ValueError('XOR requires binary domain')
    try:
        if q==2:
            k,t,e,f,rebuild,piv=project(n,tables,xors);stats.update(core=k,free=f,pivots=piv)
        else:
            k=n;t=table_normalize(q,tables);e=();f=0;rebuild=lambda x:x
    except Contradiction:return (0,None),dict(route='contradiction',seconds=perf_counter()-start)
    # Natural order, reverse, traversal, neighbor-walk reverse; no learned tuning.
    nat=tuple(range(k));struct=structural_order(k,t,e)
    orders=list(dict.fromkeys((nat,nat[::-1],struct,struct[::-1])))
    plans=[(certificate(k,q,t,e,o),o) for o in orders]
    cert,order=min(plans)
    stats.update(certificate_total=cert[0],certificate_peak=cert[1],table_width=cert[2],rank_cut=cert[3],
                 order_options=len(orders),first_order_certificate=plans[0][0][0])
    # These are sufficient upper bounds, not necessary costs. Large bound selects fallback.
    if cert[0]<=cap:
        try:
            comp=Syndrome(k,t,e,order,cap=cap,seconds=seconds) if q==2 else Frontier(k,q,t,order,cap=cap,seconds=seconds)
            a,w=comp.query(count=True)
            if a:
                w=rebuild(w);assert verify(n,q,tables,xors,w)
            return (a*(1<<f),w),dict(route='compiled_quotient',seconds=perf_counter()-start,**stats,compiled_nodes=comp.stats.get('nodes',0))
        except Budget:pass
    en=Engine(q,cache=True,split=True,affine=True,limit=250000,seconds=seconds)
    try:
        (a,w),st=en.run(k,t,e)
        if a:w=rebuild(w);assert verify(n,q,tables,xors,w)
        return (a*(1<<f),w),dict(route='residual_fallback',seconds=perf_counter()-start,**stats,run=st)
    except Budget:raise
