"""V10 portfolio: structural quotient, quadratic contraction, V9 algebra/fallback.
Every route returns exact count and a verified witness; budget is unknown.
"""
from polinomios import *
from cociente import Quotient,choose
from cuadraticas import one,system,compact_system
from puerta import find as find_cut,solve as solve_cut
from motor import solve as v9,dense
from time import perf_counter

def solve(n,ps,seconds=8,cap=250000):
    t=perf_counter();deadline=t+seconds;src=tuple(ps);attempts=[]
    def remaining():return deadline-perf_counter()
    def finish(a,w,route,more):
        if a:assert w is not None and all(not evalp(p,sum(x<<i for i,x in enumerate(w))) for p in src)
        return (a,w),dict(route=route,seconds=perf_counter()-t,attempts=attempts,**more)
    def routes(k,eqs,slice_time,force_quot=False):
        if not eqs:return (1<<k,(0,)*k),dict(method='free')
        # A small quadratic row rank gives a polynomial conditional method.
        if max(map(deg,eqs),default=0)<=2:
            base=compact_system(eqs);m=len(base)
            if m==0:return (1<<k,(0,)*k),dict(method='free')
            if m==1:
                a,w,st=one(k,base[0]);return (a,w),dict(method='quadratic_pairs',**st)
            if m<=6 and k<=160:
                try:
                    a,w,st=system(k,base,seconds=max(0.01,slice_time));return (a,w),dict(method='quadratic_characters',**st)
                except Budget:attempts.append('characters_budget')
        if max(map(deg,eqs),default=0)>2 and len(eqs)<=4:
            cut=find_cut(eqs,4)
            if cut is not None and len(cut)+len(eqs)<=8 and (len(eqs)==1 or k<=160):
                try:
                    a,w,st=solve_cut(k,eqs,cut,seconds=max(0.01,min(slice_time,remaining())))
                    return (a,w),dict(method="degree_cut",**st)
                except Budget:attempts.append("degree_cut_budget")
        order,stats=choose(k,eqs,rank_cap=300000)
        # Bound is sufficient but not necessary; allow finite speculative compilation.
        if stats['selected_bound']<=12 or force_quot:
            try:
                q=Quotient(k,eqs,order,cap=cap,seconds=max(0.01,min(slice_time,remaining())),rank_cap=300000)
                a,w=q.query(count=True);return (a,w),dict(method='residual_quotient',**q.stats,**{z:v for z,v in stats.items() if z not in q.stats})
            except Budget:attempts.append('quotient_budget')
        return None,stats
    try:ps=normalize(src)
    except Contradiction:return finish(0,None,'contradiction',{})
    # Try exact cheap representation first; no empirical model selection.
    # For large mixed circuits, first use V9's proven functional reduction.
    if len(ps)<=16 or n<=20:
        z,st=routes(n,ps,max(0.01,remaining()*.45))
        if z is not None:return finish(*z,st['method'],{k:v for k,v in st.items() if k not in ('method','seconds')})
    if remaining()<=0:raise Budget('planner')
    try:active,res,defs,st=eliminate(n,ps,deadline,enable_lift=True)
    except Contradiction:return finish(0,None,'algebraic_contradiction',{})
    ids={v:i for i,v in enumerate(sorted(active))}
    pp=tuple(dense(p,ids) for p in res);k=len(active)
    # Decode reduced coordinates through exact definitions.
    if remaining()<=0:raise Budget('preparation')
    z,qst=routes(k,pp,max(0.01,remaining()*.55),force_quot=(k<=18))
    if z is None:
        if remaining()<=0:raise Budget('fallback')
        (a,w),more=v9(k,eqs=pp,seconds=remaining(),algebra=False)
        qst={'method':'v9_fallback','fallback':more}
    else:a,w=z
    if a:
        bits=sum(x<<v for v,x in zip(sorted(active),w));bits=rebuild(bits,defs)
        witness=tuple(bits>>i&1 for i in range(n))
    else:witness=None
    return finish(a,witness,'algebra+'+qst['method'],{'algebra':st,'backend':qst})
