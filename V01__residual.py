"""Simplificar la representación tras deducir conocimiento.
Fija lo determinado, proyecta relaciones y separa componentes independientes.
Aplica el mismo procedimiento a cualquier CSP extensional.
"""
from decanta import *
from frontera import frontier
from cierre import closure
from time import perf_counter
from math import prod

def components(n,q,cs,domains):
    vals={i:tuple(v for v in range(q) if d&(1<<v)) for i,d in enumerate(domains)}
    active={i for i in range(n) if len(vals[i])>1}
    assignment=[vals[i][0] if vals[i] else None for i in range(n)]
    reduced=set();adj={i:set() for i in active}
    for c in cs:
        remain=[j for j,v in enumerate(c.vs) if v in active]
        allowed={tuple(a[j] for j in remain) for a in c.allowed if all(a[j] in vals[v] for j,v in enumerate(c.vs))}
        if not allowed:return None,assignment
        if not remain:continue
        vs=tuple(c.vs[j] for j in remain)
        if len(allowed)==prod(len(vals[v]) for v in vs):continue
        reduced.add(Constraint(vs,tuple(sorted(allowed))))
        for v in vs:adj[v].update(set(vs)-{v})
    comp=[]
    while active:
        r=min(active);todo=[r];seen={r}
        while todo:
            for v in adj[todo.pop()]-seen:seen.add(v);todo.append(v)
        active-=seen;orig=tuple(sorted(seen));maps={v:i for i,v in enumerate(orig)}
        decode=[vals[v] for v in orig];encode={v:{a:i for i,a in enumerate(vals[v])} for v in orig}
        q2=max(map(len,decode));out=[]
        for c in reduced:
            if c.vs[0] not in seen:continue
            out.append(Constraint(tuple(maps[v] for v in c.vs),tuple(sorted(tuple(encode[v][a] for v,a in zip(c.vs,tup)) for tup in c.allowed))))
        out.sort(key=lambda c:(len(c.vs),c.vs,c.allowed))
        unary=[Constraint((i,),tuple((a,) for a in range(len(vs)))) for i,vs in enumerate(decode) if len(vs)!=q2]
        comp.append((orig,decode,q2,unary,out))
    return comp,assignment

def solve_residual(n,q,cs,domains,cap=300000):
    t=perf_counter();comps,a=components(n,q,cs,domains)
    if comps is None:return {'status':'ok','count':0,'witness':None,'ms':(perf_counter()-t)*1000,'components':[]}
    count=1;details=[]
    for orig,decode,q2,unary,out in comps:
        order=graph_order(len(orig),unary+out);m=MDD(len(orig),q2,order,cap=cap)
        rank={v:i for i,v in enumerate(order)}
        out.sort(key=lambda c:(max(rank[v] for v in c.vs),len(c.vs),c.vs))
        try:
            r=m.compile(unary);r=m.compile(out,r)
            sol=m.witness(r);cnt=m.count(r)
            detail={'method':'diagram','n':len(orig),'q':q2,'nodes':len(m.nodes),'live':m.reachable(r),'count':cnt}
        except Budget:
            f=frontier(len(orig),q2,unary+out,order)
            if f['status']!='ok':return {'status':'budget','components':details+[{'n':len(orig),'q':q2,'diagram_nodes':len(m.nodes),'frontier':f}],'ms':(perf_counter()-t)*1000}
            cnt=f['count'];sol=f['witness'];detail={'method':'frontier','n':len(orig),'q':q2,'peak':f['peak'],'count':cnt}
        details.append(detail);count*=cnt
        if not cnt:return {'status':'ok','count':0,'witness':None,'components':details,'ms':(perf_counter()-t)*1000}
        for v,d,x in zip(orig,decode,sol):a[v]=d[x]
    assert verify(a,cs,n,q)
    return {'status':'ok','count':count,'witness':a,'components':details,'ms':(perf_counter()-t)*1000}
