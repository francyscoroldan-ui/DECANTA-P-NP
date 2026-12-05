"""Prueba alternativa: relajación lineal exact-cover vía scipy (opcional).
La solución solo se acepta si es integral y pasa el verificador independiente.
No se supone que la unicidad entera implique unicidad de la relajación.
"""
from decantar import parse,verify,UNITS
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
import numpy as np
import json,sys,time,statistics
A=lil_matrix((324,729),dtype=float)
for i in range(81):
 for d in range(9):A[i,9*i+d]=1
for u,unit in enumerate(UNITS):
 for d in range(9):
  for i in unit:A[81+9*u+d,9*i+d]=1
A=A.tocsr()
def solve(p):
 bounds=[(0,1)]*729
 for i,v in enumerate(p):
  if v:
   for d in range(9):bounds[9*i+d]=(1,1) if d==v-1 else (0,0)
 res=linprog(np.zeros(729),A_eq=A,b_eq=np.ones(324),bounds=bounds,method='highs')
 if not res.success:return 'inconsistent' if res.status==2 else 'error'
 mat=res.x.reshape(81,9)
 if not np.all(np.isclose(mat,np.round(mat),atol=1e-7)):return 'fractional'
 b=list(map(int,mat.argmax(axis=1)+1))
 return 'solved' if verify(p,b) else 'error'
if __name__=='__main__':
 report=json.load(open(sys.argv[1]))
 for name,g in report['groups'].items():
  counts={}; durations=[]
  for row in g['rows']:
   t=time.perf_counter(); status=solve(parse(row['puzzle'])); durations.append((time.perf_counter()-t)*1000)
   counts[status]=counts.get(status,0)+1
   row['linear']=status
  g['linear_summary']={'counts':counts,'median_ms':statistics.median(durations),'extra_solved':sum(row['pairs']!='solved' and row['linear']=='solved' for row in g['rows'])}
  print(name,g['linear_summary'],flush=True)
 json.dump(report,open(sys.argv[1],'w'),indent=2)
