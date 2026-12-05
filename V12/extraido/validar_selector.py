import selector_cert as s
from itertools import product
from collections import Counter
stats=Counter()
for m in (1,2,3):
    models=[tuple(v for r in rows for v in r) for rows in product(s.ROWS,repeat=m) if all(r[0]==rows[0][0] for r in rows)]
    for p in product((-1,0,1),repeat=3*m):
        pins=[(i,b) for i,b in enumerate(p) if b>=0];a=s.solve(m,pins);assert s.check(m,pins,a);assert (a[0]=='sat')==any(all(w[i]==b for i,b in pins) for w in models);stats[a[0]]+=1
assert s.solve(1,[(0,0),(0,1)])[0]=='unsat'
print(dict(stats), 'total',sum(stats.values()),'+1 conflicting pin case')
