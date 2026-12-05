"""Earlier 24 independent problems, exact cap-two verification; plus small checks."""
import json,random,statistics,time,sys,ctypes as C,importlib.util
from pathlib import Path
from itertools import product,combinations
from decanta import *
import planner as p
import benchmark as b
ROOT=Path(__file__).parent
old=json.load(open(ROOT/'resultados_v1.json'))
rng=random.Random(20261205);i=0;b.stage='independientes_v1'
# Decision cost measured with V4. Independently re-check cardinality capped at 2.
rows=[]
for name,q,sizes in [('3-SAT',2,(30,40)),('coloracion_3',3,(20,28)),('cobertura_exacta',2,(30,40))]:
 for n in sizes:
    for k in range(4):
        planted=[rng.randrange(q) for _ in range(n)]
        if name=='3-SAT':
            cs=[]
            for _ in range(round(4.25*n)):
                vs=tuple(sorted(rng.sample(range(n),3)));signs=[rng.randrange(2) for _ in vs]
                if k%2==0 and not any(planted[v]==s for v,s in zip(vs,signs)):signs[0]=planted[vs[0]]
                cs.append(clause(vs,signs))
        elif name=='coloracion_3':
            pairs=[(i,j) for i,j in combinations(range(n),2) if k%2 or planted[i]!=planted[j]]
            cs=[neq(i,j,3) for i,j in rng.sample(pairs,min(round(2.4*n),len(pairs)))]
        else:
            selected=set(rng.sample(range(n),n//3));others=set(range(n))-selected;cs=[]
            for _ in range(round(1.5*n)):
                vs=tuple(sorted(rng.sample(range(n),3))) if k%2 else tuple(sorted(rng.sample(sorted(selected),1)+rng.sample(sorted(others),2)))
                cs.append(one(vs))
        ref=old['independent'][i];i+=1;cat=ref['reference_category'];assert (ref['family'],ref['n'],ref['id'])==(name,n,k)
        t=time.perf_counter_ns();plan=p.compile_plan(n,q,cs,1);prep=(time.perf_counter_ns()-t)/1e3
        t=time.perf_counter_ns();x=plan.solve();us=(time.perf_counter_ns()-t)/1e3
        assert x['status']!='budget' and x['count']==int(cat>0)
        t=time.perf_counter_ns();z=p.u.solve(n,q,cs,2,seconds=3);count_us=(time.perf_counter_ns()-t)/1e3
        assert z['status']!='budget' and z['count']==cat
        r=dict(family=name,n=n,q=q,id=k,expected=cat,count=z['count'],decision_us=us,compile_us=prep,capped_count_us=count_us,kind=plan.kind)
        r.update(p.verify_measure(plan,x));rows.append(r)
json.dump(rows,open(ROOT/'resultados_independientes_v1.json','w'),indent=2)
# 300 random CSP exact exhaustive decision checks, different domain sizes.
R=random.Random(79901);tested=0
for i in range(300):
 n=R.randrange(1,8);q=R.randrange(2,5);cs=[]
 for j in range(R.randrange(1,12)):
  vs=tuple(R.sample(range(n),R.randrange(1,min(4,n)+1)));a=tuple(z for z in product(range(q),repeat=len(vs)) if R.random()<.55)
  cs.append(Constraint(vs,a))
 e=any(verify(a,cs,n,q) for a in product(range(q),repeat=n));pl=p.compile_plan(n,q,cs,1);x=pl.solve()
 assert x['status']!='budget' and x['count']==int(e)
 if e:assert verify(x['witness'],cs,n,q)
 tested+=1
# Sudoku independent solver from first experiment; include multi-answer and contradictions.
spec=importlib.util.spec_from_file_location('referencia_sudoku',ROOT/'referencia_sudoku.py');ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
board=json.load(open(ROOT/'sudokus.json'))['Sudoku 17 pistas'][0]['solution']
sudoku_cases=100;counts={0:0,1:0,2:0}
for i in range(sudoku_cases):
 g=[0]*81
 for j in R.sample(range(81),R.randrange(10,61)):g[j]=int(board[j])
 if i%5==0:
  g[0]=g[1]=1
 a,st=ref.baseline(g,2);e=len(a);counts[e]+=1
 out=(p.I*81)();ss=(C.c_longlong*4)()
 for mode in (0,1):
  x=p.SUD(p.arr(v-1 for v in g),2,3000,mode,out,ss)
  assert x==e
  if e:assert ref.verify(g,[v+1 for v in out])
json.dump(dict(independent=24,random_csp=tested,sudoku_cases=sudoku_cases,sudoku_categories=counts),open(ROOT/'validacion_adicional.json','w'),indent=2)
print('24 independent, 300 CSP, 100 Sudoku counts',counts,flush=True)
