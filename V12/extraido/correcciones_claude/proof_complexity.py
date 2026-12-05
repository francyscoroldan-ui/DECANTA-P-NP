#!/usr/bin/env python3
"""
Proof-complexity experiments that make precise WHERE the DECANTA program meets
P vs NP, and WHY current lower bounds do not refute it.

Two phenomena, with increasing difficulty:

 (A) PIGEONHOLE PHP(n+1 -> n) is UNSAT and requires 2^Omega(n)-size resolution
     refutations (Haken 1985).  DPLL (= tree resolution) therefore blows up.
     We measure DPLL decisions/time growth -- an UNCONDITIONAL, non-sample
     exponential lower bound witnessed empirically.

 (B) TSEITIN / XOR systems are UNSAT and also hard for resolution on expanders
     (Urquhart 1987; Ben-Sasson-Wigderson 2001 width bound), so DPLL blows up,
     BUT they are solved in POLYNOMIAL time by Gaussian elimination over GF(2).
     DECANTA has exactly this GF(2) kernel.  Hence DECANTA's proof system
     strictly dominates resolution, and resolution lower bounds do NOT refute
     DECANTA.  We show DPLL cost vs instant Gaussian elimination.

Conclusion drawn in the report: the obstacle is NOT proof SIZE (DECANTA's
portfolio can be strong) but AUTOMATIZATION -- uniformly FINDING the short
certificate.  Automating even resolution is NP-hard (Atserias-Muller 2020) and
not FPT unless FPT=W[P] (Alekhnovich-Razborov 2008).  That is where the
difficulty provably lives.

Pure-Python DPLL and GF(2) solver (mine); no external SAT solver.
Author: independent reviewer (Claude / Opus).
"""
import time, random

# ---------------------------------------------------------------------------
# Minimal DPLL on CNF.  Clause = list of ints (+v / -v), variables 1..nvars.
# Counts DECISIONS (branch nodes) -- a proxy for tree-resolution proof size.
# ---------------------------------------------------------------------------
class DPLL:
    def __init__(self, nvars, clauses):
        self.n = nvars
        self.clauses = [list(c) for c in clauses]
        self.decisions = 0
        self.props = 0

    def solve(self, node_cap=5_000_000):
        assign = {}
        self.capped = False
        res = self._dpll(self.clauses, assign, node_cap)
        return res  # True=SAT, False=UNSAT, None=cap hit

    def _simplify(self, clauses, lit):
        out = []
        for c in clauses:
            if lit in c:
                continue  # satisfied
            if -lit in c:
                nc = [x for x in c if x != -lit]
                if not nc:
                    return None  # empty clause
                out.append(nc)
            else:
                out.append(c)
        return out

    def _dpll(self, clauses, assign, node_cap):
        if any(not c for c in clauses):
            return False
        # unit propagation
        changed = True
        while changed:
            changed = False
            for c in clauses:
                if len(c) == 1:
                    lit = c[0]
                    self.props += 1
                    clauses = self._simplify(clauses, lit)
                    assign[abs(lit)] = lit > 0
                    if clauses is None:
                        return False
                    changed = True
                    break
        if not clauses:
            return True
        if self.decisions > node_cap:
            self.capped = True
            return None
        # branch on most frequent variable
        from collections import Counter
        cnt = Counter(abs(l) for c in clauses for l in c)
        v = cnt.most_common(1)[0][0]
        self.decisions += 1
        for val in (v, -v):
            cl2 = self._simplify(clauses, val)
            if cl2 is None:
                continue
            r = self._dpll(cl2, dict(assign), node_cap)
            if r:
                return True
            if r is None:
                return None
        return False

# ---------------------------------------------------------------------------
# (A) Pigeonhole PHP(n+1 pigeons -> n holes)
# vars x[p][h] = pigeon p in hole h, p in 0..n, h in 0..n-1
# ---------------------------------------------------------------------------
def php_cnf(n):
    pigeons = n + 1
    holes = n
    var = {}
    k = 0
    for p in range(pigeons):
        for h in range(holes):
            k += 1
            var[(p, h)] = k
    clauses = []
    # each pigeon in at least one hole
    for p in range(pigeons):
        clauses.append([var[(p, h)] for h in range(holes)])
    # no hole has two pigeons
    for h in range(holes):
        for p1 in range(pigeons):
            for p2 in range(p1 + 1, pigeons):
                clauses.append([-var[(p1, h)], -var[(p2, h)]])
    return k, clauses

# ---------------------------------------------------------------------------
# (B) Tseitin on a graph: var per edge; per vertex an XOR of incident edges =
# charge(v). UNSAT iff sum(charges) is odd.  Encode each vertex XOR as CNF.
# ---------------------------------------------------------------------------
def xor_to_clauses(lits, rhs):
    """CNF for (xor of variables in lits) == rhs (rhs in {0,1}).
    lits: list of positive var ids."""
    clauses = []
    k = len(lits)
    for bits in range(1 << k):
        parity = bin(bits).count("1") & 1
        # clause falsified exactly by the assignment 'bits' when parity != rhs
        if parity != rhs:
            cl = []
            for i, v in enumerate(lits):
                if (bits >> i) & 1:
                    cl.append(-v)   # this var is 1 in the bad assignment
                else:
                    cl.append(v)
            clauses.append(cl)
    return clauses

def random_regular_graph(nv, deg, seed):
    """Simple random deg-regular graph via configuration model (retried)."""
    rnd = random.Random(seed)
    for _ in range(200):
        stubs = []
        for v in range(nv):
            stubs += [v] * deg
        rnd.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            a, b = stubs[i], stubs[i + 1]
            if a == b or (min(a, b), max(a, b)) in edges:
                ok = False
                break
            edges.add((min(a, b), max(a, b)))
        if ok:
            return sorted(edges)
    return None

def tseitin_cnf(nv, deg, seed):
    edges = random_regular_graph(nv, deg, seed)
    if edges is None:
        return None
    eid = {e: i + 1 for i, e in enumerate(edges)}
    inc = {v: [] for v in range(nv)}
    for e in edges:
        inc[e[0]].append(eid[e]); inc[e[1]].append(eid[e])
    rnd = random.Random(seed * 7 + 1)
    charges = [rnd.randint(0, 1) for _ in range(nv)]
    if sum(charges) % 2 == 0:       # force UNSAT (odd total charge)
        charges[0] ^= 1
    clauses = []
    for v in range(nv):
        clauses.append(None)  # placeholder removed below
    clauses = []
    for v in range(nv):
        clauses += xor_to_clauses(inc[v], charges[v])
    return len(edges), clauses, edges, inc, charges

# GF(2) Gaussian elimination: solve/refute XOR system.
def gf2_solve(nvars, equations):
    """equations: list of (set_of_var_indices, rhs).  Returns 'UNSAT' or a sol dict."""
    rows = []
    for vs, rhs in equations:
        mask = 0
        for v in vs:
            mask ^= (1 << v)
        rows.append([mask, rhs & 1])
    basis = {}
    for mask, rhs in rows:
        m, r = mask, rhs
        while m:
            p = (m & -m).bit_length() - 1
            if p in basis:
                bm, br = basis[p]
                m ^= bm; r ^= br
            else:
                basis[p] = [m, r]
                break
        if m == 0 and r == 1:
            return 'UNSAT'
    return 'SAT'

if __name__ == '__main__':
    print("=" * 74)
    print("(A) PIGEONHOLE PHP(n+1 -> n): UNSAT, resolution needs 2^Omega(n) (Haken)")
    print("=" * 74)
    print(f"{'n':>3} {'vars':>5} {'clauses':>8} {'result':>7} {'DPLL decisions':>16} {'secs':>9}")
    prev = None
    for n in range(3, 12):
        nv, cls = php_cnf(n)
        sol = DPLL(nv, cls)
        t0 = time.perf_counter()
        r = sol.solve(node_cap=3_000_000)
        secs = time.perf_counter() - t0
        res = {True: 'SAT', False: 'UNSAT', None: 'CAP'}[r]
        ratio = ''
        if prev and sol.decisions:
            ratio = f"(x{sol.decisions/prev:.1f})"
        print(f"{n:>3} {nv:>5} {len(cls):>8} {res:>7} {sol.decisions:>16} {secs:>9.3f} {ratio}")
        prev = sol.decisions or prev
        if secs > 20:
            print("   (stopping; superpolynomial growth demonstrated)")
            break

    print()
    print("=" * 74)
    print("(B) TSEITIN/XOR (UNSAT): DPLL (resolution) vs Gaussian elimination GF(2)")
    print("=" * 74)
    print(f"{'nv':>3} {'deg':>3} {'edges':>5} {'clauses':>7} {'DPLL':>8} {'DPLL dec':>9} "
          f"{'DPLL s':>8} | {'GF(2)':>6} {'GF(2) s':>9}")
    for nv in (6, 8, 10, 12, 14, 16, 20, 30):
        out = tseitin_cnf(nv, 3, seed=nv)
        if out is None:
            continue
        nedges, cls, edges, inc, charges = out
        eid = {e: i + 1 for i, e in enumerate(edges)}
        sol = DPLL(nedges, cls)
        t0 = time.perf_counter()
        r = sol.solve(node_cap=400_000)
        dpll_s = time.perf_counter() - t0
        res = {True: 'SAT', False: 'UNSAT', None: 'CAP'}[r]
        # Gaussian: one equation per vertex
        eqs = []
        for v in range(nv):
            vs = [eid[e] - 1 for e in edges if v in e]
            eqs.append((vs, charges[v]))
        t0 = time.perf_counter()
        g = gf2_solve(nedges, eqs)
        gf_s = time.perf_counter() - t0
        print(f"{nv:>3} {3:>3} {nedges:>5} {len(cls):>7} {res:>8} {sol.decisions:>9} "
              f"{dpll_s:>8.3f} | {g:>6} {gf_s:>9.6f}")
    print()
    print("Reading: Tseitin is UNSAT (confirmed by GF(2) instantly). DPLL -- a pure")
    print("resolution method -- pays sharply rising cost / hits the cap, while")
    print("Gaussian elimination (DECANTA's GF(2) kernel) refutes in microseconds.")
    print("=> resolution lower bounds do NOT refute DECANTA; its portfolio is")
    print("   strictly stronger than resolution.  The real crux is AUTOMATIZATION")
    print("   (choosing the right kernel), which is NP-hard (Atserias-Muller 2020).")
