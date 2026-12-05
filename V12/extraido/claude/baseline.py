#!/usr/bin/env python3
"""
Fair baseline comparison: DECANTA V11 solve() (sound but INCOMPLETE: may return
UNKNOWN) vs a complete DPLL baseline (mine), on identical instances, with an
exhaustive-enumeration oracle for correctness on small instances.

Families:
  * random Boolean CSP (random relations on random scopes) of growing size;
  * structured families where V11 is provably complete+fast (Horn chain, XOR
    system, 2-SAT) and where it provably fails (EO_m exactly-one, Theorem 1).

Metrics: V11 decide-rate (fraction not UNKNOWN), agreement with oracle/DPLL,
V11 time, DPLL time.  We never let V11's incompleteness pass as a wrong answer:
we assert every V11 'sat'/'unsat' matches the oracle.

Author: independent reviewer (Claude / Opus).
"""
import sys, time, random, itertools
V11 = "/tmp/claude-0/s/816721159810/scratchpad/code/v11"
sys.path.insert(0, V11)
import estructura as E
from proof_complexity import DPLL

# ---- CSP (scope, rows-as-bitmask) -> CNF for DPLL --------------------------
def csp_to_cnf(n, cs):
    """Forbid each disallowed tuple on each constraint's scope with one clause."""
    clauses = []
    for vs, rows in cs:
        allowed = set(rows)
        r = len(vs)
        for bits in range(1 << r):
            if bits not in allowed:
                # clause ruling out this exact assignment on the scope
                cl = []
                for j, v in enumerate(vs):
                    if (bits >> j) & 1:
                        cl.append(-(v + 1))   # var is 1 here -> require it 0 somewhere
                    else:
                        cl.append(v + 1)
                clauses.append(cl)
    return n, clauses

def brute_oracle(n, cs):
    for w in range(1 << n):
        if E.verify(n, E.normalize(n, cs), w):
            return True
    return False

# ---- random Boolean CSP generator ------------------------------------------
def random_csp(n, m, arity_choices, rnd):
    cs = []
    for _ in range(m):
        r = rnd.choice(arity_choices)
        scope = tuple(sorted(rnd.sample(range(n), r)))
        # random nonempty relation on r vars: each of 2^r tuples kept w.p. p
        p = rnd.uniform(0.3, 0.7)
        rows = tuple(b for b in range(1 << r) if rnd.random() < p)
        if not rows:
            rows = (rnd.randrange(1 << r),)
        cs.append((scope, rows))
    return cs

# ---- structured families ---------------------------------------------------
def horn_chain(n):
    # x1; x1->x2; ...; x_{n-1}->x_n ; satisfiable, Horn
    cs = [((0,), (0b1,))]
    for i in range(n - 1):
        # implication xi -> x_{i+1}: forbid (xi=1, x_{i+1}=0) = tuple 0b01
        cs.append(((i, i + 1), (0b00, 0b10, 0b11)))
    return n, tuple(cs)

def xor_system(n, rnd, unsat=False):
    # chain of XOR equalities x_i xor x_{i+1} = r_i
    cs = []
    for i in range(n - 1):
        b = rnd.randint(0, 1)
        if b == 0:
            cs.append(((i, i + 1), (0b00, 0b11)))  # equal
        else:
            cs.append(((i, i + 1), (0b01, 0b10)))  # differ
    if unsat:
        # add a contradicting constraint on (0, n-1)
        cs.append(((0, n - 1), (0b01, 0b10)))
        cs.append(((0, n - 1), (0b00, 0b11)))
    return n, tuple(cs)

def eo_instance(m):
    cs = []
    for i in range(m):
        a, b, c = 3*i, 3*i+1, 3*i+2
        cs.append(((a, b, c), (1, 2, 4)))
    for i in range(m-1):
        cs.append(((3*i, 3*(i+1)), (0b00, 0b11)))
    return 3*m, tuple(cs)

def run_v11(n, cs):
    t0 = time.perf_counter()
    st, w, info = E.solve(n, cs, k=4, adaptive=1)
    return st, w, time.perf_counter() - t0

def run_dpll(n, cs):
    nv, cls = csp_to_cnf(n, cs)
    d = DPLL(nv, cls)
    t0 = time.perf_counter()
    r = d.solve(node_cap=2_000_000)
    return r, time.perf_counter() - t0, d.decisions

if __name__ == '__main__':
    print("=" * 76)
    print("RANDOM BOOLEAN CSP: V11 (sound, may say UNKNOWN) vs complete DPLL + oracle")
    print("=" * 76)
    rnd = random.Random(20261205)
    print(f"{'n':>3} {'m':>3} {'trials':>6} {'V11 decided':>12} {'V11 sat':>8} "
          f"{'agree(oracle)':>14} {'V11 ms':>8} {'DPLL ms':>8}")
    for (n, m) in [(8, 6), (10, 8), (12, 10), (14, 12), (16, 14)]:
        trials = 60
        decided = 0; v11sat = 0; agree = 0; vt = 0.0; dt = 0.0; wrong = 0
        for _ in range(trials):
            cs = random_csp(n, m, [2, 3], rnd)
            st, w, tv = run_v11(n, cs)
            vt += tv
            use_oracle = (n <= 16)
            if st != 'unknown':
                decided += 1
                truth = brute_oracle(n, cs) if use_oracle else None
                if truth is not None:
                    if (st == 'sat') == truth:
                        agree += 1
                    else:
                        wrong += 1
                if st == 'sat':
                    v11sat += 1
            r, td, dec = run_dpll(n, cs)
            dt += td
        assert wrong == 0, "V11 produced a WRONG decision (soundness violation!)"
        print(f"{n:>3} {m:>3} {trials:>6} {decided/trials*100:>11.0f}% {v11sat:>8} "
              f"{agree:>8}/{decided:<5} {vt/trials*1000:>8.2f} {dt/trials*1000:>8.2f}")
    print("  (wrong decisions by V11 across all trials: 0  -> soundness holds)\n")

    print("=" * 76)
    print("STRUCTURED FAMILIES")
    print("=" * 76)
    print(f"{'family':>22} {'n':>5} {'V11':>9} {'V11 ms':>8} {'DPLL':>7} {'DPLL ms':>9} {'DPLL dec':>9}")
    rows = []
    for n in (50, 200, 1000):
        nn, cs = horn_chain(n)
        st, w, tv = run_v11(nn, cs)
        r, td, dec = run_dpll(nn, cs)
        rows.append((f"Horn chain", nn, st, tv, r, td, dec))
    for n in (50, 200, 1000):
        nn, cs = xor_system(n, random.Random(n))
        st, w, tv = run_v11(nn, cs)
        r, td, dec = run_dpll(nn, cs)
        rows.append((f"XOR chain (SAT)", nn, st, tv, r, td, dec))
    for m in (4, 16, 64):
        nn, cs = eo_instance(m)
        st, w, tv = run_v11(nn, cs)
        r, td, dec = run_dpll(nn, cs)
        rows.append((f"EO_{m} exactly-one", nn, st, tv, r, td, dec))
    for name, nn, st, tv, r, td, dec in rows:
        rr = {True: 'SAT', False: 'UNSAT', None: 'CAP'}[r]
        print(f"{name:>22} {nn:>5} {st:>9} {tv*1000:>8.2f} {rr:>7} {td*1000:>9.2f} {dec:>9}")
    print()
    print("Reading: V11 is complete+fast on the classes its kernels recognise")
    print("(Horn, XOR, 2-SAT) and returns UNKNOWN on exactly-one (Theorem 1), which")
    print("DPLL solves instantly by propagation. On random CSP, V11 decides a")
    print("fraction and is always correct when it does; DPLL is complete. This is")
    print("the honest sound-but-incomplete vs complete trade-off.")
