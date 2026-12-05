#!/usr/bin/env python3
"""Experimento DECANTAR: sudoku 9x9, plantillas por dígito, sin ramificación.
Dependencias: solo Python 3.10+. Uso: python decantar.py <81 caracteres>.
"""
from itertools import permutations
from time import perf_counter
from functools import lru_cache
import argparse, json

N=9
FULL=(1<<9)-1
ROWS=[tuple(9*r+c for c in range(9)) for r in range(9)]
COLS=[tuple(9*r+c for r in range(9)) for c in range(9)]
BOXES=[tuple(9*r+c for r in range(b//3*3,b//3*3+3) for c in range(b%3*3,b%3*3+3)) for b in range(9)]
UNITS=ROWS+COLS+BOXES
CELL_UNITS=[tuple(u for u in UNITS if i in u) for i in range(81)]
PEERS=[tuple(sorted(set().union(*CELL_UNITS[i])-{i})) for i in range(81)]

def parse(s):
    s=''.join(s.split()).replace('.','0')
    if len(s)!=81 or any(c not in '0123456789' for c in s): raise ValueError("Se requieren 81 dígitos (0 o punto = vacío)")
    return tuple(map(int,s))

def verify(puzzle, board):
    return (board is not None and len(board)==81 and
        all(1<=v<=9 for v in board) and
        all(not a or a==b for a,b in zip(puzzle,board)) and
        all(len({board[i] for i in u})==9 for u in UNITS))

@lru_cache(maxsize=1)
def templates():
    # Each digit occurs once per row, column and box. Each pattern is a permutation.
    pats=[]
    for p in permutations(range(9)):
        if all(len({p[r]//3 for r in range(b,b+3)})==3 for b in (0,3,6)):
            pats.append(tuple(9*r+c for r,c in enumerate(p)))
    assert len(pats)==46656
    sz=(len(pats)+7)//8
    index=[bytearray(sz) for _ in range(81)]
    for k,p in enumerate(pats):
        for i in p: index[i][k//8]|=1<<(k%8)
    ix=tuple(int.from_bytes(x,'little') for x in index)
    return tuple(pats),ix,(1<<len(pats))-1

def decant(puzzle,pair_limit=0):
    """Safe filtering. No guesses. Pair support optional, bounded by domain size.
    Returns status solved, stalled or inconsistent, not a proof of UNSAT when stalled."""
    pats,ix,allp=templates()
    ds=[allp]*9
    for i,v in enumerate(puzzle):
        if v:
            for d in range(9):
                ds[d]&=ix[i] if d==v-1 else allp^ix[i]
    initial=sum(x.bit_count() for x in ds)
    rounds=pair_checks=0
    snapshots=[initial]
    cells=[0]*81
    while True:
        rounds+=1
        old=ds.copy()
        if any(not x for x in ds):
            return dict(status='inconsistent',board=None,rounds=rounds,initial=initial,remaining=0,trace=snapshots,pair_checks=pair_checks)
        cells=[0]*81
        for i,m in enumerate(ix):
            can=0
            forced=0
            for d in range(9):
                domain=ds[d]
                if domain&m:
                    can|=1<<d
                    if not domain & (allp^m): forced|=1<<d
            if not can or forced.bit_count()>1:
                return dict(status='inconsistent',board=None,rounds=rounds,initial=initial,remaining=0,trace=snapshots,pair_checks=pair_checks)
            if forced: can=forced
            cells[i]=can
        for i,can in enumerate(cells):
            if can.bit_count()==1:
                m=ix[i]
                for d in range(9):
                    ds[d]&=m if can==(1<<d) else allp^m
        if any(not x for x in ds):
            return dict(status='inconsistent',board=None,rounds=rounds,initial=initial,remaining=0,trace=snapshots,pair_checks=pair_checks)
        if all(x.bit_count()==1 for x in ds):
            b=[0]*81
            for d,domain in enumerate(ds):
                for i in pats[domain.bit_length()-1]: b[i]=d+1
            if not verify(puzzle,b):
                return dict(status='inconsistent',board=None,rounds=rounds,initial=initial,remaining=0,trace=snapshots,pair_checks=pair_checks)
            return dict(status='solved',board=b,rounds=rounds,initial=initial,remaining=9,trace=snapshots+[9],pair_checks=pair_checks)
        if ds==old and pair_limit:
            # For each pattern belonging to digit d, each other digit must
            # have at least one pattern disjoint from it. Only delete if no support.
            for d in sorted(range(9),key=lambda d:ds[d].bit_count()):
                if ds[d].bit_count()>pair_limit: continue
                cur=ds[d]
                while cur:
                    bit=cur&-cur; cur^=bit
                    pat=pats[bit.bit_length()-1]
                    for e in range(9):
                        if e==d: continue
                        pair_checks+=1
                        support=ds[e]
                        for i in pat:
                            support&=allp^ix[i]
                            if not support: break
                        if not support:
                            ds[d]^=bit
                            break
        remaining=sum(x.bit_count() for x in ds)
        if ds==old:
            return dict(status='stalled',board=None,rounds=rounds,initial=initial,remaining=remaining,trace=snapshots,pair_checks=pair_checks,forced_cells=sum(c.bit_count()==1 for c in cells))
        snapshots.append(remaining)

def baseline(puzzle,limit=1,branch=True):
    """Independent exact cell solver: naked/hidden singles + MRV search.
    With limit=2 counts up to two solutions, so detects non-uniqueness."""
    domains=[FULL]*81
    stats={'nodes':0,'branches':0}
    def eliminate(a,i,b):
        if not a[i]&b: return True
        a[i]^=b
        v=a[i]
        if not v: return False
        if v.bit_count()==1:
            for j in PEERS[i]:
                if not eliminate(a,j,v): return False
        for unit in CELL_UNITS[i]:
            places=[j for j in unit if a[j]&b]
            if not places: return False
            if len(places)==1 and not assign(a,places[0],b): return False
        return True
    def assign(a,i,b):
        other=a[i]&~b
        while other:
            v=other&-other; other^=v
            if not eliminate(a,i,v): return False
        return bool(a[i]&b)
    for i,d in enumerate(puzzle):
        if d and not assign(domains,i,1<<(d-1)): return [],stats
    solutions=[]
    def dfs(a):
        stats['nodes']+=1
        if all(v.bit_count()==1 for v in a):
            b=[v.bit_length() for v in a]
            assert verify(puzzle,b)
            solutions.append(b); return
        if not branch:return
        i=min((i for i in range(81) if a[i].bit_count()>1),key=lambda i:a[i].bit_count())
        options=a[i]
        while options and len(solutions)<limit:
            b=options&-options; options^=b
            stats['branches']+=1
            c=a.copy()
            if assign(c,i,b): dfs(c)
    dfs(domains)
    return solutions,stats

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('puzzle')
    ap.add_argument('--pair-limit',type=int,default=256)
    args=ap.parse_args()
    p=parse(args.puzzle)
    t=perf_counter(); templates(); init=perf_counter()-t
    t=perf_counter(); r=decant(p,args.pair_limit); elapsed=perf_counter()-t
    t=perf_counter(); s,stat=baseline(p,limit=2); search=perf_counter()-t
    assert not r['board'] or r['board'] in s or len(s)==2
    print(json.dumps({'clues':sum(bool(x) for x in p),'precompute_s':init,'decant_seconds':elapsed,'decant':r,
                      'reference_seconds':search,'solutions_up_to_2':len(s),'reference_solution':s[0] if s else None,'reference_stats':stat},indent=2))
