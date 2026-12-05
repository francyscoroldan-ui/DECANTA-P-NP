# Task #9 findings — independent audits of §1,§2,§4,§5 + V12 self-validation

All checks use MY OWN brute-force oracles (audit_*.py), not V12's code paths,
except the final validar12 reproduction which runs their harness verbatim.

## §1 quotient (motor12.quotient/lift)  [audit_quotient.py; logs_audit_quotient.txt]
4000 adversarial Boolean CSP (n<=10), incl. empty/full/parity/constant relations.
 * UNSAT verdict exact (1950 UNSAT claims all match brute 0-solutions).
 * reduced solution set lifts to the EXACT original solution set (bijection):
   injective, onto, every lift verifies; #SAT preserved (len(reduced)==#truth).
 * 1808 nontrivial reductions exercised.
 * end-to-end motor12.solve(count=True/False) decision+#SAT == brute on all 4000.
RESULT: 4000/4000, 0 discrepancies. §1 bijection + multiplicity preservation CONFIRMED.

## §2 renamable-Horn (motor12.renamed_horn semantic; motor12.rename_cnf syntactic)
                                           [audit_horn.py; logs_audit_horn.txt]
Oracle: exists GLOBAL sign s in {0,1}^n making every relation AND-closed (Horn).
 * renamed_horn: 3000 trials, recognition exact (non-'unknown' <=> renaming exists),
   decision exact (sat/unsat vs brute SAT; witnesses verify). 3000/3000.
 * rename_cnf : 3000 trials, recognition + decision exact. 3000/3000.
RESULT: the 2-SAT-over-complementation-bits reduction is sound AND complete. CONFIRMED.

## §4 modular / SNF (modular.image_size, modular.analyze)  [audit_modular.py]
3000 trials, q in {2,3,4,5,6,8,9,12} (composite stressed), Hx=b mod q.
 * compatibility (b in colspace) exact; count == q^n/|M| exact vs brute.  3000/3000.
 * 'width' field proven to equal |M_P ∩ M_F| (interface size across a column cut),
   matching the 2nd isomorphism theorem |M_P||M_F|/|M_P+M_F|; 1144/1144 compatible
   cases match brute intersection size.
RESULT: #sol=q^n/|M|, compatibility, and residual width all CONFIRMED (dep: sympy SNF).

## §5 signed OCT (occ.signed_cut, iterative compression)  [audit_occ.py]
2500 random signed graphs (n<=7, k<=3). Oracle: min signed-vertex-deletion to
balance (union-find+parity), s=1 => endpoints differ, s=0 => equal.
 * completeness: whenever a <=k deletion exists (2221 cases), signed_cut returns a
   valid B with |B|<=k and the remainder balanced.
 * soundness: whenever none exists (279 cases), signed_cut returns None.
RESULT: 2500/2500. OCT iterative compression complete + sound. CONFIRMED.

## V12 self-validation reproduced (validar12.py)  [their harness, verbatim]
Ran clean, exit 0, every internal assertion passed. Numbers:
  small: 2400 quotient; 4800 decisions+counts (1746 SAT, 3054 UNSAT), 0 errors
  rename 656, OCT 261, energy 250 decided/0 unknown, modular 350,
  EO cyclic to n=24576 (count 2^m+1 / 0), parity rings, random-3SAT threshold.
Regenerated resultados12.json is BIT-IDENTICAL (modulo timing fields) to the
SHIPPED resultados12.json -> the shipped numbers are genuine, not fabricated.

OVERALL: every V12 claim the mission flagged "especially" for §1,§2,§4,§5 is
independently confirmed. No counterexample found. Remaining flagged item,
"UNSAT certificates", is addressed by task #10 (portable Farkas/LP certificate).
