"""Entrada común para problemas de restricciones finitas.
Formato JSON: {n: N, q: Q, constraints: [{vs: [indices], allowed: [[values],...]},...]}.
Salida: count exacto, witness, o budget/desconocido.
"""
from decanta import *
from cierre import closure
from residual import solve_residual
import json,sys
def solve_common(n,q,cs,cap=300000):
    r=closure(n,q,cs)
    if r['status']=='inconsistent':return {'status':'ok','count':0,'witness':None,'ms':r['ms'],'method':'closure','closure':r}
    if r['status']=='solved':return {'status':'ok','count':1,'witness':r['witness'],'ms':r['ms'],'method':'closure','closure':r}
    x=solve_residual(n,q,cs,r['domains'],cap)
    x['ms']+=r['ms'];x['method']='residual';x['closure']=r
    return x
if __name__=='__main__':
    d=json.load(open(sys.argv[1]) if len(sys.argv)>1 else sys.stdin)
    n,q=d['n'],d['q'];assert n>0 and q>0
    cs=[]
    for c in d['constraints']:
        vs=tuple(c['vs']);a=tuple(tuple(x) for x in c['allowed'])
        assert vs and len(set(vs))==len(vs) and all(0<=i<n for i in vs)
        assert all(len(t)==len(vs) and all(0<=v<q for v in t) for t in a)
        cs.append(Constraint(vs,tuple(sorted(set(a)))))
    print(json.dumps(solve_common(n,q,cs),indent=2))
