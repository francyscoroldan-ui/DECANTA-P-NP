#!/usr/bin/env python3
"""
THEOREM 2 (independent contribution): detecting a minimum strong backdoor to a
single Schaefer class is NP-hard -- proved by a direct reduction from VERTEX
COVER that uses DECANTA's own obstruction Lemma.

REDUCTION.  Given a graph G=(V,E), build a Boolean CSP with one variable per
vertex and, for each edge {u,v} in E, the disequality constraint  u != v
(relation {01,10}).  The disequality relation is NOT meet-closed (Horn):
AND(01,10)=00 is not in it, with disagreement set {u,v}; and fixing either
endpoint makes the residual a singleton (Horn-closed).  Therefore, by the
Lemma, the Horn-obstruction hypergraph H_meet equals G exactly, and a set B is
a strong Horn-backdoor IFF B is a vertex cover of G.  Minimum strong
Horn-backdoor = minimum vertex cover, which is NP-complete (Karp 1972). QED.

Scope (honest): this shows the *recognition* sub-step of the backdoor method is
NP-hard for a fixed single class when k is part of the input.  (For FIXED k the
bounded search O(d^k poly) is polynomial, as V11 uses; and V11 happens to solve
this particular disequality family directly through its 2-SAT/affine kernels,
because != is bijunctive and affine.  The point is the general recognition
problem, which -- together with Atserias-Muller automatization hardness -- shows
the "find the right transformation" step is where P vs NP actually sits.)

Verification: for random graphs, min Horn-backdoor (via obstruction hypergraph
+ exact hitting set) == min vertex cover (independent exact solver).
"""
import sys, random
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/code/v11")
import estructura as E
from backdoor_lower_bound import min_hitting_set, obstruction_edges_global

def neq_csp(edges, n):
    # relation {01,10}: bit0=value of first scope var, bit1=second. 01 -> int 0b10=2? 
    # scope (u,v): mask bit0=val(u), bit1=val(v). (u=0,v=1)->bit1 set=2; (u=1,v=0)->bit0 set=1.
    cs = [((u, v), (0b01, 0b10)) for (u, v) in edges]
    return n, tuple(cs)

def min_vertex_cover(n, edges):
    """Exact min vertex cover via branch & bound (my own)."""
    edges = [set(e) for e in edges]
    best = [n]
    def bb(es, chosen):
        if not es:
            best[0] = min(best[0], chosen); return
        if chosen + len(_matching_lb(es)) > best[0]:  # weak lb
            pass
        if chosen >= best[0]:
            return
        u, v = next(iter(es))
        for pick in (u, v):
            rest = [e for e in es if pick not in e]
            bb(rest, chosen + 1)
    def _matching_lb(es):
        used = set(); m = []
        for e in es:
            if not (e & used):
                used |= e; m.append(e)
        return m
    bb(edges, 0)
    return best[0]

def random_graph(n, p, seed):
    rnd = random.Random(seed)
    return [(u, v) for u in range(n) for v in range(u+1, n) if rnd.random() < p]

if __name__ == '__main__':
    print("THEOREM 2 verification: min strong Horn-backdoor == min vertex cover\n")
    print(f"{'n':>3} {'edges':>6} {'min Horn-backdoor':>18} {'min vertex cover':>17} {'equal':>6}")
    allok = True
    rnd = random.Random(1)
    for trial in range(20):
        n = rnd.randint(4, 11)
        p = rnd.uniform(0.3, 0.7)
        edges = random_graph(n, p, rnd.randint(0, 10**9))
        if not edges:
            continue
        nn, cs = neq_csp(edges, n)
        csn = E.normalize(nn, cs)
        hb = min_hitting_set(obstruction_edges_global(csn, 'meet'))
        vc = min_vertex_cover(n, edges)
        eq = (hb == vc)
        allok &= eq
        print(f"{n:>3} {len(edges):>6} {hb:>18} {vc:>17} {str(eq):>6}")
    print()
    assert allok
    print("-> min strong Horn-backdoor equals min vertex cover on every random graph,")
    print("   confirming the reduction.  Hence backdoor recognition is NP-hard.")
