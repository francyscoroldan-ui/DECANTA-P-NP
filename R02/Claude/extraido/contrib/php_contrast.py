#!/usr/bin/env python3
"""Contrast on pigeonhole PHP_{h+1,h}:
   - V12 motor12.solve (budget max_nodes=512, as validar12 uses) -> reproduces
     UNSAT for small h, UNKNOWN for h=5,6 (AUDITORIA's observation).
   - My portable Farkas certificate decides ALL h with an O(h^2)-checkable proof.
   - Round-1 DPLL baseline (repaired) decides all but with blowing-up node counts.
Separates 'no certificate found under budget' (UNKNOWN) from a real UNSAT proof."""
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted")
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/contrib")
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted/correcciones_claude")
import motor12 as M
from fractions import Fraction as F
import farkas, php_separation as PS
import proof_complexity as PC   # repaired DPLL baseline

def php_relations(m, n):
    """PHP_{m,n} as V12 relations (scope, rows-as-bitmasks)."""
    def Vr(i, j): return i * n + j
    cs = []
    for i in range(m):                              # pigeon axiom: not all-zero over its n holes
        scope = tuple(Vr(i, j) for j in range(n))
        rows = tuple(r for r in range(1 << n) if r != 0)
        cs.append((scope, rows))
    for j in range(n):                              # hole pairwise: not (1,1)
        for i in range(m):
            for i2 in range(i + 1, m):
                cs.append(((Vr(i, j), Vr(i2, j)), (0, 1, 2)))
    return m * n, cs

def php_cnf_for_dpll(m, n):
    def V(i, j): return i * n + j + 1
    cl = [[V(i, j) for j in range(n)] for i in range(m)]
    for j in range(n):
        for i in range(m):
            for i2 in range(i + 1, m):
                cl.append([-V(i, j), -V(i2, j)])
    return m * n, cl

print(f"{'holes h':>7} {'pigeons':>7} | {'V12 motor12':>22} | {'Farkas cert':>26} | {'DPLL baseline':>22}")
print("-"*92)
for h in (2, 3, 4, 5, 6):
    m = h + 1
    nv, cs = php_relations(m, h)
    t0 = time.perf_counter()
    st, c, w, info = M.solve(nv, cs, count=False, max_nodes=512, depth=12, cut=2)
    v12t = time.perf_counter() - t0
    v12 = f"{st} ({info['nodes']}nd,{v12t*1e3:.0f}ms)"

    # Farkas certificate (construct + independently verify)
    A, b, y, cliques = PS.php_certificate(m, h)
    t0 = time.perf_counter()
    okv = farkas.verify_farkas(A, b, y)
    ct = time.perf_counter() - t0
    fk = f"UNSAT verified={okv} ({len(A)}rows,{ct*1e3:.1f}ms)"

    # DPLL baseline (repaired), capped
    nvd, cl = php_cnf_for_dpll(m, h)
    d = PC.DPLL(nvd, cl)
    t0 = time.perf_counter()
    res = d.solve(node_cap=200000)
    dt = time.perf_counter() - t0
    dres = {True:'SAT', False:'UNSAT', None:'cap-hit'}[res]
    dp = f"{dres} ({d.decisions}dec,{dt*1e3:.0f}ms)"

    print(f"{h:>7} {m:>7} | {v12:>22} | {fk:>26} | {dp:>22}")

print("\nLegend: nd=recursive nodes, dec=DPLL decisions, rows=certificate constraints.")
print("V12 UNKNOWN at h>=5 under budget  vs  Farkas: a real, portable, O(h^2)-checkable UNSAT proof.")
