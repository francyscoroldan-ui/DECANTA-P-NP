from residual import *
from tercera_prueba import sudoku_constraints
import json,sys,statistics
p=sys.argv[1];r=json.load(open(p));s=r['sudoku_9x9_sample']
for i,row in enumerate(s['rows']):
    if row['closure']['status']!='stalled':continue
    cs=sudoku_constraints(row['puzzle'])
    res=solve_residual(81,9,cs,row['closure']['domains'])
    row['residual']=res
    if res['status']=='ok':assert res['count']==1 and ''.join(str(v+1) for v in res['witness'])==row['solution']
    print('residual',i,81-row['closure']['fixed'],res['status'],round(res['ms'],2),[(x['n'],x['q']) for x in res['components']],flush=True)
s['solved_residual']=sum(row.get('residual',{}).get('status')=='ok' for row in s['rows'])
s['solved_any']=sum(row['closure']['status']=='solved' or row.get('residual',{}).get('status')=='ok' or row.get('reduced_diagram',{}).get('status')=='ok' for row in s['rows'])
print('TOTAL',s['solved_any'],s['solved_residual'],flush=True)
json.dump(r,open(p,'w'),indent=2)
