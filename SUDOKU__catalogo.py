"""Demostración de la vía de precompilación: recuperar una solución conocida
aunque se permuten símbolos, filas/bandas, columnas/pilas o se transponga.
No es un solucionador general. Ante falta de correspondencia se abstiene."""
from collections import defaultdict
from decantar import parse,verify
from time import perf_counter_ns
import json,random,statistics,sys

def transpose(b):return tuple(b[c*9+r] for r in range(9) for c in range(9))
def fingerprint(p):
    clues=[(i//9,i%9,v) for i,v in enumerate(p) if v]
    edges=[]
    for r,c,v in clues:
        edges.append([((r==s)|((c==t)<<1)|((r//3==s//3)<<2)|((c//3==t//3)<<3)|((v==w)<<4)) for s,t,w in clues])
    colors=[0]*len(clues)
    for _ in range(3):
        colors=[hash((colors[i],tuple(sorted((edge,colors[j]) for j,edge in enumerate(row))))) for i,row in enumerate(edges)]
    return tuple(sorted(colors)), clues, colors

def complete_mapping(part, grouped):
    if len(set(part.values()))!=len(part):return None
    if grouped:
        groups={}
        for a,b in part.items():
            if a//3 in groups and groups[a//3]!=b//3:return None
            groups[a//3]=b//3
        if len(groups)!=3 or len(set(groups.values()))!=3:return None
        for a in range(9):
            if a not in part:
                opts=[b for b in range(3*groups[a//3],3*groups[a//3]+3) if b not in part.values()]
                if len(opts)!=1:return None
                part[a]=opts[0]
    else:
        missing=set(range(1,10))-part.keys(); targets=set(range(1,10))-set(part.values())
        if len(missing)>1:return None
        if missing:part[missing.pop()]=targets.pop()
    return part

class Catalog:
    def __init__(self,examples):
        self.index=defaultdict(list)
        for p,s in examples:
            assert verify(p,s)
            for bp,bs in [(p,s),(transpose(p),transpose(s))]:
                key,clues,colors=fingerprint(bp)
                if len(set(colors))!=len(colors): continue
                self.index[key].append((dict(zip(colors,clues)),bs))
    def query(self,p):
        key,clues,colors=fingerprint(p)
        if len(set(colors))!=len(colors):return None
        for orig,sol in self.index.get(key,[]):
            rmap={}; cmap={}; dmap={}; good=True
            for color,(r,c,d) in zip(colors,clues):
                rr,cc,dd=orig[color]
                for m,a,b in ((rmap,rr,r),(cmap,cc,c),(dmap,dd,d)):
                    if a in m and m[a]!=b:good=False;break
                    m[a]=b
                if not good:break
            if not good: continue
            rmap=complete_mapping(rmap,True);cmap=complete_mapping(cmap,True);dmap=complete_mapping(dmap,False)
            if not (rmap and cmap and dmap):continue
            b=[0]*81
            for i,x in enumerate(sol):b[9*rmap[i//9]+cmap[i%9]]=dmap[x]
            if verify(p,b):return b
        return None

def transformed(p,s,rng):
    bands=rng.sample(range(3),3); stacks=rng.sample(range(3),3)
    rows=[3*b+x for b in bands for x in rng.sample(range(3),3)]
    cols=[3*b+x for b in stacks for x in rng.sample(range(3),3)]
    symbols=[0]+rng.sample(range(1,10),9)
    if rng.randrange(2):p,s=transpose(p),transpose(s)
    return tuple(symbols[p[9*r+c]] for r in rows for c in cols),tuple(symbols[s[9*r+c]] for r in rows for c in cols)

if __name__=='__main__':
    path=sys.argv[1]; report=json.load(open(path))
    pairs=[(parse(r['puzzle']),parse(r['solution'])) for r in report['groups']['17_pistas']['rows']]
    training,holdout=pairs[:224],pairs[224:]
    t=perf_counter_ns(); cat=Catalog(training); pre=(perf_counter_ns()-t)/1e6
    rng=random.Random(20261204); elapsed=[]; hits=errors=0
    for p,s in training:
        pp,ss=transformed(p,s,rng)
        t=perf_counter_ns(); got=cat.query(pp); elapsed.append((perf_counter_ns()-t)/1e6)
        if got is not None:
            hits+=1;errors+=not (tuple(got)==ss and verify(pp,got))
    hold_hits=hold_errors=0
    for p,s in holdout:
        pp,ss=transformed(p,s,rng); got=cat.query(pp)
        if got is not None:hold_hits+=1;hold_errors+=tuple(got)!=ss
    res={'indexed_puzzles':len(training),'index_keys':len(cat.index),'precompute_ms':pre,'transformed_hits':hits,
         'transformed_errors':errors,'holdout_puzzles':len(holdout),'holdout_hits':hold_hits,'holdout_errors':hold_errors,
         'median_query_ms':statistics.median(elapsed)}
    print(res)
    report['catalog_demo']=res
    json.dump(report,open(path,'w'),indent=2)
