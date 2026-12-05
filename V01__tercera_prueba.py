from decanta import *
from cierre import *
from benchmark import compile_once
import json,random,statistics,sys
from itertools import combinations
def sudoku_constraints(p):
    units=[tuple(9*r+c for c in range(9)) for r in range(9)]+[tuple(9*r+c for r in range(9)) for c in range(9)]+[tuple(9*r+c for r in range(b//3*3,b//3*3+3) for c in range(b%3*3,b%3*3+3)) for b in range(9)]
    pairs=sorted({tuple(sorted(pair)) for u in units for pair in combinations(u,2)})
    return [neq(i,j,9) for i,j in pairs]+[fixed(i,int(d)-1,9) for i,d in enumerate(p) if d not in '0.']
def run(path,catalog):
    report=json.load(open(path));p=report['sudoku_9x9']['puzzle'];cs=sudoku_constraints(p)
    result=closure(81,9,cs)
    assert result['status']=='solved'
    print('9x9 closure',{k:v for k,v in result.items() if k not in ('domains','witness')},flush=True)
    report['sudoku_9x9']['closure']=result
    rng=random.Random(20261205)
    lines=rng.sample(open(catalog).read().splitlines(),64)
    rows=[]
    for k,line in enumerate(lines):
        p,s,n=line.split();cs=sudoku_constraints(p);r=closure(81,9,cs)
        assert n=='1' and r['status']!='inconsistent'
        if r['status']=='solved':assert ''.join(str(v+1) for v in r['witness'])==s
        else:
            for i,v in enumerate(s):assert r['domains'][i]&(1<<(int(v)-1))
        row={'puzzle':p,'solution':s,'closure':r}
        if r['status']=='stalled':
            cs2=restrict(cs,r['domains'],9);order=graph_order(81,cs2)
            # Apply domain filters first, then all relations.
            constraints=[c for c in cs2 if len(c.vs)==1];others=[c for c in cs2 if len(c.vs)>1]
            a=compile_once(81,9,constraints,others,order,cap=150000)
            if a['status']=='ok':
                assert a['count']==1 and ''.join(str(v+1) for v in a['witness'])==s
            row['reduced_diagram']=a
        rows.append(row)
        if (k+1)%16==0:print('sample',k+1,flush=True)
    report['sudoku_9x9_sample']={'size':len(rows),'solved_closure':sum(r['closure']['status']=='solved' for r in rows),
       'solved_after_diagram':sum(r.get('reduced_diagram',{}).get('status')=='ok' for r in rows),
       'median_closure_ms':statistics.median(r['closure']['ms'] for r in rows),
       'median_fixed':statistics.median(r['closure']['fixed'] for r in rows),'rows':rows}
    print({k:v for k,v in report['sudoku_9x9_sample'].items() if k!='rows'},flush=True)
    json.dump(report,open(path,'w'),indent=2)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
