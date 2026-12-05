from motor_comun import *
import benchmark as b
from itertools import product,combinations
import json,random,statistics,sys
def assert_count(x,n,q,cs,exact):
    assert x['status']=='ok'
    assert x['count']==exact
    assert x['witness'] is None if exact==0 else verify(x['witness'],cs,n,q)

def run(path):
    report=json.load(open(path));rng=random.Random(20261206)
    for i in range(200):
        n=rng.randint(1,7);q=rng.choice([2,3]);cs=[]
        for _ in range(rng.randint(0,8)):
            vs=tuple(rng.sample(range(n),rng.randint(1,min(3,n))))
            if len(vs)==2 and rng.random()<0.4:cs.append(neq(*vs,q))
            else:cs.append(Constraint(vs,tuple(a for a in product(range(q),repeat=len(vs)) if rng.random()<0.5)))
        brute=sum(verify(a,cs,n,q) for a in product(range(q),repeat=n))
        assert_count(solve_common(n,q,cs),n,q,cs,brute)
    report['common_oracle_cases']=200
    b.rng.seed(b.SEED);b.oracle_test()
    groups=[('sudoku_4x4',16,4,*b.sudoku())]
    for name,fn,q,sizes in [('3-SAT',b.sat_base,2,(12,18,24)),('coloracion_3',b.color_base,3,(8,12,16)),('cobertura_exacta',b.cover_base,2,(12,18,24))]:
        for n in sizes:groups.append((name,n,q,*fn(n)))
    for g,(name,n,q,base,qs) in zip(report['groups'],groups):
        for row,extra in zip(g['rows'],qs):
            cs=base+extra;x=solve_common(n,q,cs)
            assert_count(x,n,q,cs,row['cold']['count'])
            row['common']=x
        g['common']={'ok':len(g['rows']),'median_ms':statistics.median(r['common']['ms'] for r in g['rows']),
                     'closure_only':sum(r['common']['method']=='closure' for r in g['rows'])}
        print(name,n,g['common'],flush=True)
    # exact decomposition control: 20 disconnected pairs, 2^20 solutions
    cs=[eq(i,i+20,2) for i in range(20)]
    x=solve_common(40,2,cs);assert_count(x,40,2,cs,2**20)
    report['common_equality_control']=x
    print('control',x['count'],len(x['components']),flush=True)
    json.dump(report,open(path,'w'),indent=2)
if __name__=='__main__':run(sys.argv[1])
