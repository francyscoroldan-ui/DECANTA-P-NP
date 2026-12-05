#!/usr/bin/env python3
"""Independent audit of §2 renamable-Horn:
 (1) motor12.renamed_horn  (semantic, relations)  -- recognition + decision
 (2) motor12.rename_cnf    (syntactic, CNF)       -- recognition + decision
Oracles:
 * brute_renamable: exists a GLOBAL sign s in {0,1}^n s.t. every relation,
   complemented by s on its scope, is closed under bitwise AND (meet/Horn).
 * brute SAT via V11 verify / direct clause check.
"""
import sys, random, itertools
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted")
import motor12 as M
from v11 import estructura as e

# ---------- (1) renamed_horn ----------
def meet_closed(rows):
    S=set(rows)
    return all((a & b) in S for a in S for b in S)

def brute_renamable_rel(n, cs):
    # exists global s: every relation complemented on its scope is meet-closed
    for s in range(1<<n):
        ok=True
        for vs,rr in cs:
            t=sum(((s>>v)&1)<<j for j,v in enumerate(vs))
            if not meet_closed([r ^ t for r in rr]): ok=False; break
        if ok: return True
    return False

def brute_sat_rel(n, cs):
    csn=e.normalize(n,cs)
    return any(e.verify(n,csn,w) for w in range(1<<n))

def rand_rel(n, rng):
    m=rng.randint(1,4); cs=[]
    for _ in range(m):
        r=rng.randint(1,3); scope=tuple(rng.sample(range(n),min(r,n)))
        rr=tuple(b for b in range(1<<len(scope)) if rng.random()<rng.uniform(.3,.9))
        if not rr: rr=(rng.randrange(1<<len(scope)),)
        cs.append((scope,rr))
    return tuple(cs)

# ---------- (2) rename_cnf ----------
def brute_renamable_cnf(n, clauses):
    for s in range(1<<n):
        ok=True
        for c in clauses:
            # apply renaming: literal x>0 on var v flips if s bit v set
            npos=0
            for x in c:
                v=abs(x)-1; sign = (x>0)
                if (s>>v)&1: sign = not sign
                if sign: npos+=1
            if npos>1: ok=False; break
        if ok: return True
    return False

def brute_sat_cnf(n, clauses):
    for w in range(1<<n):
        if all(any(((w>>(abs(x)-1))&1)==(x>0) for x in c) for c in clauses):
            return True
    return False

if __name__=="__main__":
    rng=random.Random(2024)
    # --- renamed_horn ---
    tot=0; rec_ok=0; dec_ok=0; rec_bug=[]; dec_bug=[]
    for _ in range(3000):
        n=rng.randint(1,8); cs=rand_rel(n,rng)
        st,w=M.renamed_horn(n,cs)   # arity_cap default 8
        bren=brute_renamable_rel(n,cs); bsat=brute_sat_rel(n,cs)
        tot+=1
        # recognition: renamed_horn returns non-'unknown' IFF it found a renaming to Horn
        recognized = (st!='unknown')
        if recognized==bren: rec_ok+=1
        else: rec_bug.append((n,cs,st,'brute_renamable=',bren))
        # decision (only when recognized): must match brute SAT and witness must verify
        if st=='sat':
            good = bsat and (w is not None) and e.verify(n,e.normalize(n,cs),w)
        elif st=='unsat':
            good = (not bsat)
        else:
            good = True  # unknown: no decision claim
        if good: dec_ok+=1
        else: dec_bug.append((n,cs,st,w,'bsat=',bsat))
    print(f"renamed_horn: trials={tot} recognition_ok={rec_ok} decision_ok={dec_ok} "
          f"rec_bugs={len(rec_bug)} dec_bugs={len(dec_bug)}")
    for b in rec_bug[:5]: print("   REC BUG:", b)
    for b in dec_bug[:5]: print("   DEC BUG:", b)

    # --- rename_cnf ---
    ctot=0; crec=0; cdec=0; crb=[]; cdb=[]
    for _ in range(3000):
        n=rng.randint(1,8); m=rng.randint(1,6); clauses=[]
        for _ in range(m):
            w=rng.randint(1,3); vs=rng.sample(range(1,n+1),min(w,n))
            c=[v if rng.random()<.5 else -v for v in vs]
            clauses.append(c)
        st,wit=M.rename_cnf(n,clauses)
        bren=brute_renamable_cnf(n,clauses); bsat=brute_sat_cnf(n,clauses)
        ctot+=1
        if (st!='unknown')==bren: crec+=1
        else: crb.append((n,clauses,st,bren))
        if st=='sat':
            ok=bsat and wit is not None and all(any(((wit>>(abs(x)-1))&1)==(x>0) for x in c) for c in clauses)
        elif st=='unsat':
            ok=not bsat
        else:
            ok=True
        if ok: cdec+=1
        else: cdb.append((n,clauses,st,wit,bsat))
    print(f"rename_cnf  : trials={ctot} recognition_ok={crec} decision_ok={cdec} "
          f"rec_bugs={len(crb)} dec_bugs={len(cdb)}")
    for b in crb[:5]: print("   REC BUG:", b)
    for b in cdb[:5]: print("   DEC BUG:", b)
    assert not (rec_bug or dec_bug or crb or cdb), "renamable-Horn discrepancy"
    print("-> §2 renamable-Horn (semantic + syntactic): recognition and decision exact on all trials.")
