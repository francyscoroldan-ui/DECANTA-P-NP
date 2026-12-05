from test_adaptive6 import *
from test_localcats_optimized import group_rules,solve
from itertools import product
R=Random(600061);out=[]
for i in range(300):
 n=R.randint(2,8);q=R.choice([2,3])
 def rules():
  cs=[]
  for _ in range(R.randint(1,8)):
   v=tuple(R.sample(range(n),R.randint(1,min(3,n))))
   a=tuple(t for t in product(range(q),repeat=len(v)) if R.random()<.65)
   cs.append(Constraint(v,a))
  return cs
 b=rules();e=rules();ind=Categories(n,q,b);valid=[x for x in product(range(q),repeat=n) if verify(x,b+e,n,q)]
 a=native_setup(ind);a6=(*a[:3],len(ind.nodes),*a[3:]);z=query_args(ind,e);w=(I*n)();st=(C.c_longlong*3)()
 have=NAV6(*a6,*z,w,1,st);assert have==int(bool(valid)),(i,n,q,have,len(valid))
 if have:assert verify(w,b+e,n,q)
 lc,ww,_=solve(n,q,group_rules(n,q,b)+e,1000);assert lc==have and (not lc or verify(ww,b+e,n,q))
 out.append(dict(i=i,n=n,q=q,solutions=len(valid),verified=True))
(ROOT/'validacion6.json').write_text(json.dumps(out,indent=2))
print('300 cases exact brute force verified')
