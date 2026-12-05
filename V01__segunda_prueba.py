"""Repite las 102 consultas con la frontera y añade instancias nuevas más difíciles."""
from decanta import *
from frontera import *
import benchmark as b
from itertools import combinations
import json,statistics,sys,gc,random

def check_result(x,cs,n,q,refcat,exact=None):
    if x['status']!='ok':return
    if refcat is not None:assert min(2,x['count'])==refcat,(x,refcat)
    if exact is not None:assert x['count']==exact,(x,exact)
    assert x['witness'] is None if x['count']==0 else verify(x['witness'],cs,n,q)

def run(path):
    report=json.load(open(path))
    b.rng.seed(b.SEED);assert b.oracle_test()==100
    groups=[('sudoku_4x4',16,4,*b.sudoku())]
    for name,fn,q,sizes in [('3-SAT',b.sat_base,2,(12,18,24)),('coloracion_3',b.color_base,3,(8,12,16)),('cobertura_exacta',b.cover_base,2,(12,18,24))]:
        for n in sizes:groups.append((name,n,q,*fn(n)))
    for g,(name,n,q,base,qs) in zip(report['groups'],groups):
        assert (g['family'],g['n'],g['q'])==(name,n,q)
        for row,extra in zip(g['rows'],qs):
            cs=base+extra;order=graph_order(n,cs)
            f=frontier(n,q,cs,order)
            check_result(f,cs,n,q,row['reference_category'],row['cold'].get('count'))
            row['frontier']=f
        ok=[r['frontier'] for r in g['rows'] if r['frontier']['status']=='ok']
        g['frontier']={'ok':len(ok),'median_ms':statistics.median(x['ms'] for x in ok) if ok else None,'median_width':statistics.median(r['frontier']['width'] for r in g['rows']),'max_states':max(x['peak'] for x in ok) if ok else None}
        print(name,n,g['frontier'],flush=True)
    # adversarial equality example, compare widths with exact theoretical count
    for row in report['control_orden']:
        k=row['pairs'];n=k*2;cs=[eq(i,i+k,2) for i in range(k)]
        a=frontier(n,2,cs,tuple(range(n)));f=frontier(n,2,cs,graph_order(n,cs))
        for x in (a,f):check_result(x,cs,n,2,2,2**k)
        row['frontier_natural']=a;row['frontier_guided']=f
        print('frontier_control',k,a['status'],a['peak'],f['status'],f['peak'],flush=True)
    rng=random.Random(b.SEED+1)
    report['independent']=[]
    # Fresh instances unrelated to shared bases: random / planted across harder dimensions.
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
                    selected=set(rng.sample(range(n),n//3));others=set(range(n))-selected
                    cs=[]
                    for _ in range(round(1.5*n)):
                        vs=tuple(sorted(rng.sample(range(n),3))) if k%2 else tuple(sorted(rng.sample(sorted(selected),1)+rng.sample(sorted(others),2)))
                        cs.append(one(vs))
                try:
                    (rs,_),refms=b.ms(lambda:reference(n,q,cs,limit=2,cap=25000));cat=min(2,len(rs))
                except Budget:cat=None;refms=None
                order=graph_order(n,cs)
                a=b.compile_once(n,q,cs,[],order)
                f=frontier(n,q,cs,order)
                for x in (a,f):check_result(x,cs,n,q,cat)
                if a['status']==f['status']=='ok':assert a['count']==f['count']
                row={'family':name,'n':n,'q':q,'id':k,'reference_category':cat,'reference_ms':refms,'diagram':a,'frontier':f}
                report['independent'].append(row)
                print('independent',name,n,k,cat,a['status'],f['status'],flush=True)
                gc.collect()
    # 9x9 Sudoku, an independently validated 17-clue puzzle from experiment 1.
    p='000000010400000000020000000000050407008000300001090000300400200050100000000806000'
    units=[tuple(9*r+c for c in range(9)) for r in range(9)]+[tuple(9*r+c for r in range(9)) for c in range(9)]+[tuple(9*r+c for r in range(bx//3*3,bx//3*3+3) for c in range(bx%3*3,bx%3*3+3)) for bx in range(9)]
    pairs=sorted({tuple(sorted(pair)) for u in units for pair in combinations(u,2)})
    cs=[fixed(i,int(d)-1,9) for i,d in enumerate(p) if d!='0']+[neq(i,j,9) for i,j in pairs]
    order=graph_order(81,cs)
    # Put clues before the structural relation to avoid unnecessary intermediates.
    a=b.compile_once(81,9,cs[:17],cs[17:],order,cap=300000)
    f=frontier(81,9,cs,order)
    for x in (a,f):check_result(x,cs,81,9,1,1)
    report['sudoku_9x9']={'puzzle':p,'reference_count':1,'diagram':a,'frontier':f}
    print('9x9',a['status'],f['status'],flush=True)
    with open(path,'w') as out:json.dump(report,out,indent=2)
if __name__=='__main__':run(sys.argv[1])
