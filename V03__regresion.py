import prueba as p,json
from universal import solve
p.solve=solve
p.small();p.sudoku_cases();p.sat();p.graph();p.exactcover();p.latin();p.nonograms();p.hamilton();p.subset();p.repeat_control()
json.dump(p.results,open(p.ROOT/'resultados_v3_regresion.json','w'),indent=2)
print('regression',len(p.results['cases']),sum(x['status']!='budget' for x in p.results['cases']),flush=True)
