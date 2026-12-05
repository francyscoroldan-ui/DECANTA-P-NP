#!/usr/bin/env python3
"""
CONTRIBUTION: portable Farkas UNSAT certificate for pigeonhole, with a proven
separation (where LP fails, where it succeeds, and the incomparable parity case).

All claims are exhibited constructively and checked with EXACT rationals:
  (a) base pairwise PHP LP is FEASIBLE  -> x_ij = 1/n verified in every constraint
      => no base-encoding Farkas certificate can exist (Farkas: feasible <=> no cert)
  (b) AMO-closed PHP LP is INFEASIBLE   -> explicit y (all 1's) verified by verify_farkas
      => portable, kernel-independent, O(mn)-checkable UNSAT proof; decides PHP_{n+1,n}
         for every n, incl. n=5,6 which V12 returns UNKNOWN on.
  (c) Tseitin (odd charge) LP is FEASIBLE at x=1/2 even WITH AMO closure
      => LP/Farkas provably cannot certify parity; that needs GF(2). Incomparable.
"""
import sys
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/contrib")
from fractions import Fraction as F
import farkas

# ---------------- PHP CNF ----------------
def php_clauses(m, n):
    """m pigeons, n holes. var(i,j) = i*n + j + 1  (1-based literal)."""
    def V(i, j): return i * n + j + 1
    clauses = []
    for i in range(m):                                   # pigeon i in some hole
        clauses.append([V(i, j) for j in range(n)])
    for j in range(n):                                   # hole j holds <=1 pigeon (pairwise)
        for i in range(m):
            for i2 in range(i + 1, m):
                clauses.append([-V(i, j), -V(i2, j)])
    return m * n, clauses, V

# ---------------- AMO clique closure ----------------
def amo_cliques(nvars, clauses):
    """Conflict graph of negative 2-clauses (-a,-b); greedy clique partition.
    Returns list of variable-index sets (0-based) of size >=2. Poly time."""
    adj = {v: set() for v in range(nvars)}
    for c in clauses:
        if len(c) == 2 and c[0] < 0 and c[1] < 0:
            a, b = abs(c[0]) - 1, abs(c[1]) - 1
            adj[a].add(b); adj[b].add(a)
    used = [False] * nvars; cliques = []
    # order by degree desc for better greedy cliques
    for v in sorted(range(nvars), key=lambda x: -len(adj[x])):
        if used[v] or not adj[v]:
            continue
        clique = {v}
        for u in sorted(adj[v], key=lambda x: -len(adj[x])):
            if used[u]:
                continue
            if all(u in adj[w] or u == w for w in clique):
                clique.add(u)
        if len(clique) >= 2:
            for u in clique: used[u] = True
            cliques.append(clique)
    return cliques

def build_amo_lp(nvars, clauses):
    """LP relaxation + aggregate AMO cuts (Sum_{v in clique} x_v <= 1)."""
    A, b = farkas.cnf_to_ineqs(nvars, clauses)
    cliques = amo_cliques(nvars, clauses)
    cuts = []
    for S in cliques:
        row = [F(0)] * nvars
        for v in S: row[v] = F(-1)        # -Sum x_v >= -1  (i.e. Sum<=1)
        A.append(row); b.append(F(-1)); cuts.append(sorted(S))
    return A, b, cliques, cuts

# ---------------- explicit PHP certificate ----------------
def php_certificate(m, n):
    """Return (A,b,y) for AMO-closed PHP_{m,n}; y is multipliers (all 1 on the m
    pigeon axioms and the n hole aggregates, 0 elsewhere)."""
    nvars, clauses, V = php_clauses(m, n)
    A, b, cliques, cuts = build_amo_lp(nvars, clauses)
    y = [F(0)] * len(A)
    # pigeon axioms are rows 0..m-1 (cnf_to_ineqs preserves clause order first)
    for i in range(m):
        y[i] = F(1)
    # aggregate AMO rows are the last len(cuts) rows
    base = len(A) - len(cuts)
    for t in range(len(cuts)):
        y[base + t] = F(1)
    return A, b, y, cliques

# ---------------- checks ----------------
def check_point(A, b, x):
    return all(sum(A[i][j] * x[j] for j in range(len(x))) >= b[i] for i in range(len(A)))

def run():
    print("=== (a) base pairwise PHP LP is FEASIBLE (x_ij = 1/n) ===")
    for n in range(2, 8):
        m = n + 1
        nvars, clauses, V = php_clauses(m, n)
        A, b = farkas.cnf_to_ineqs(nvars, clauses)
        x = [F(1, n)] * nvars
        ok = check_point(A, b, x)
        print(f"  PHP_{m},{n}: x=1/{n} satisfies all {len(A)} base rows? {ok}")
        assert ok, "x=1/n should satisfy base LP"
    print("  => base encoding is LP-feasible => NO base Farkas certificate exists. (sep. a proven)")

    print("\n=== (b) AMO-closed PHP LP is INFEASIBLE with explicit portable certificate ===")
    for n in range(2, 9):
        m = n + 1
        A, b, y, cliques = php_certificate(m, n)
        ok = farkas.verify_farkas(A, b, y)
        # sanity: y^T b = m - n
        ytb = sum(y[i] * b[i] for i in range(len(b)))
        print(f"  PHP_{m},{n}: #cliques={len(cliques)} (holes), verify_farkas={ok}, y^T b={ytb} (=m-n={m-n})")
        assert ok and ytb == m - n
    print("  => portable O(mn)-checkable UNSAT proof for every n. (fix b proven)")

    print("\n=== (c) Tseitin LP feasible at x=1/2 even with AMO (parity needs GF(2)) ===")
    # odd-charge Tseitin on K4 (every vertex degree 3 -> width-3 clauses, NO 2-clauses,
    # hence NO AMO cliques). total charge odd => UNSAT by the parity/handshake argument.
    def xor_clauses(varlist, rhs):
        cls = []; k = len(varlist)
        for mask in range(1 << k):
            if (bin(mask).count("1") & 1) != rhs:
                cls.append([(-varlist[t] if (mask >> t) & 1 else varlist[t]) for t in range(k)])
        return cls
    # K4 vertices 0..3; edges with 1-based var ids
    edges = {(0,1):1,(0,2):2,(0,3):3,(1,2):4,(1,3):5,(2,3):6}
    def incident(v): return [var for (a,b),var in edges.items() if a==v or b==v]
    charges = [1,0,0,0]   # sum = 1 (odd) -> UNSAT
    clauses = []
    for v in range(4):
        clauses += xor_clauses(incident(v), charges[v])
    nvars = 6
    A, b, cliques, cuts = build_amo_lp(nvars, clauses)
    xhalf = [F(1, 2)] * nvars
    ok = check_point(A, b, xhalf)
    print(f"  K4-Tseitin (odd charge): #clauses={len(clauses)}, AMO cliques={len(cliques)}, "
          f"x=1/2 satisfies all {len(A)} rows (incl. AMO)? {ok}")
    assert ok and len(cliques) == 0
    # confirm it is genuinely UNSAT (parity) by brute force
    def brute_sat(nv, cls):
        return any(all(any(((w>>(abs(l)-1))&1)==(l>0) for l in c) for c in cls) for w in range(1<<nv))
    print(f"  brute SAT of triangle-Tseitin: {brute_sat(nvars, clauses)} (False => truly UNSAT)")
    assert not brute_sat(nvars, clauses)
    print("  => LP/Farkas (even AMO-closed) CANNOT certify this UNSAT instance.")
    print("     V12's affine/GF(2) route decides it; LP decides PHP. The two certificates")
    print("     are INCOMPARABLE: controlling measures are AMO-clique/LP-rank vs GF(2)-rank.")
    print("\nALL CONSTRUCTIONS VERIFIED EXACTLY.")

if __name__ == "__main__":
    run()
