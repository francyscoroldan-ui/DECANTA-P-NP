# Task #8 findings — V8 duplicate-row bug, patch, and self-audit of my Round-1 code

## A. V8 duplicate-row bug (AUDITORIA_SIETE claim) — CONFIRMED and strengthened

The two AUDITORIA cases reproduced EXACTLY on the ORIGINAL V8 source
(scratchpad/code/v8/decanta_v8), both raising AssertionError at
hibrido.py:90  `w=rebuild(w);assert verify(n,q,tables,xors,w)`:
  * solve(1,2,[((0,),((1,),(1,)))])                      -> AssertionError (truly SAT, x0=1)
  * solve(1,2,[((0,),((0,),(0,))),((0,),((1,),))])        -> AssertionError (truly UNSAT)

Patched v8_patch fixes both and returns the correct answers:
  * case1 -> count 1, witness (1,)   (brute: [(1,)])
  * case2 -> count 0, UNSAT          (brute: [])

Independent differential regression (audit_v8dup.py), 1500 random tables with
DUPLICATE rows over domains q in {2,3,4}, tuple-row inputs, each vs brute #SAT:
  * ORIGINAL V8 : 133 silently-WRONG counts + 205 AssertionError crashes = 338/1500 (22.5%) unreliable
  * PATCHED  V8 : 0 wrong, 0 crashes  (1500/1500 match brute)

Conclusion: the root cause is that the original `simplify` did `rows=tuple(rows)`
WITHOUT deduplication, so the full-fiber test `len(rows)==q*len(projected)`
miscounts whenever rows repeat -> spurious coordinate elimination -> wrong
witness/count. The patch deduplicates + validates rows inside `table_normalize`
(and the q=2 `project` path), which removes the defect on all 1500 cases.
My regression is far broader than the 18 controls AUDITORIA cited; it both
confirms their claim and quantifies the original's failure rate.

Caveat preserved: this audits only the duplicate-row defect. It does NOT claim
the rest of the V8 API is defect-free.

## B. Self-audit: two latent bugs in my OWN Round-1 scripts — CONFIRMED (correcciones_claude is right)

The integrators flagged my claude/siggers.py and claude/proof_complexity.py for
degenerate inputs. I reproduced both honestly:

1) claude/siggers.py, siggers_search(): on an EMPTY relation (no rows),
   `rows=list(R); rr=len(rows[0])` raises IndexError.
   Fix (correcciones_claude): `if not rows: continue`.
   Mathematically correct: an empty relation is preserved vacuously by every
   polymorphism, so it imposes no constraint on Siggers existence. Verified the
   corrected version returns {'exists': True, ...} on {equality, empty}.

2) claude/proof_complexity.py, DPLL.solve(): an EMPTY input clause [] has len!=1
   so unit-prop skips it, `_simplify` never removes it, and `if not clauses`
   never fires; the solver then branches with no var left -> IndexError (never
   reports the trivially-UNSAT formula).
   Fix (correcciones_claude): `if any(not c for c in clauses): return False`.
   Correct: an empty clause is unsatisfiable, so the formula is UNSAT. Verified
   corrected solve([[1,2],[]]) == False.

Impact on my Round-1 results: NONE. Both guards fire only on degenerate inputs
(empty relation / empty clause) that my Round-1 experiments never generated
(concrete relations AND/OR/eq; proper 3-literal CNF for PHP/Tseitin/random).
The 8/8 Round-1 reproductions therefore stand. But both ARE genuine latent
crash bugs on degenerate inputs, correctly identified by the cross-audit, and I
acknowledge them. The corrections are textually inert on all non-degenerate
inputs, so they cannot change any Round-1 result.
