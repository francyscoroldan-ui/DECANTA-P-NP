from categorias import *
from native_tests import *
from itertools import product
rng=Random(305)
rows=[]
for i in range(200):
    n=rng.randint(2,8);q=rng.choice([2,3])
    def rules():
        out=[]
        for j in range(rng.randint(1,8)):
            v=tuple(rng.sample(range(n),rng.randint(1,min(3,n))))
            a=tuple(a for a in product(range(q),repeat=len(v)) if rng.random()<.6)
            out.append(Constraint(v,a))
        return out
    b=rules();e=rules();ind=Categories(n,q,b)
    valid=[x for x in product(range(q),repeat=n) if verify(x,b+e,n,q)]
    c,w,_=ind.query(e,True);assert c==len(valid)
    a=native_setup(ind);z=query_args(ind,e);out=(I*n)();st=(C.c_longlong*2)()
    ans=NAV(*a,*z,out,1,st);assert ans==bool(valid)
    if ans:assert verify(out,b+e,n,q)
    rows.append(dict(case=i,n=n,q=q,count=c,verified=True))
f,n,q,b,e,ref,order=triangle(50);r=case_group(f,n,q,b,e,ref,order)
assert r['base_solutions']==6**50
(ROOT/'resultado_stress.json').write_text(json.dumps({'random_oracle_cases':rows,'triangles_50':r},indent=2))
print('200 independent brute-force cases verified; triangle',50,r['base_solutions'],r['nodes'],r['index_total_bytes'],sum(x['status']=='ok' for x in r['queries']))
