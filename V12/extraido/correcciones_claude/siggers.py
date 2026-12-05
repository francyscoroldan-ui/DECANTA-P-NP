#!/usr/bin/env python3
"""
A Siggers/Taylor polymorphism detector -- the modern CSP-dichotomy criterion
(Bulatov 2017 / Zhuk 2017; algebraic approach of Barto-Kozik-Willard), which
DECANTA does NOT use: DECANTA only tests the six fixed Boolean Schaefer
closures.  The correct, domain-general tractability invariant for a fixed
finite template (in the idempotent / constants-added setting) is:

    CSP(Gamma) is in P   <=>   Gamma's idempotent polymorphisms contain a
                               Taylor term   <=>   a 4-ary Siggers term
    s(a,r,e,a) = s(r,a,r,e)  for all a,r,e;   otherwise CSP(Gamma) is NP-complete.

(4-ary Siggers: Siggers 2010 gave a 6-ary term; Kearnes-Markovic-McKenzie
reduced it to 4-ary.  Equivalent to the existence of a cyclic term of every
prime arity > |D|, Barto-Kozik.)

This module:
  * searches for an idempotent 4-ary Siggers polymorphism of a template by a
    backtracking CSP over the operation's value table (union-find collapses the
    idempotence + Siggers identities; polymorphism constraints are propagated);
  * (Boolean) proves EXHAUSTIVELY that for every Boolean relation of arity <= 3,
    "has a Siggers term" == "closed under one of meet/join/majority/xor"
    (DECANTA's four idempotent signatures) -- i.e. DECANTA's closure test is
    complete for Boolean *because of* this dichotomy, and the constant
    signatures zero/one are a different (non-idempotent) story;
  * (domain 3) decides tractability of non-Boolean templates DECANTA cannot
    reach: 3-colouring (the disequality relation; NP-complete -> no Siggers),
    affine x+y+z=0 mod 3 (Malcev -> Siggers found), a majority template
    (-> Siggers found).

No DECANTA code imported for the detector itself.
Author: independent reviewer (Claude / Opus). Python 3.10+ standard library.
"""
from itertools import product

# ----------------------------------------------------------------------------
# Operation value table for a 4-ary op over domain d: index by (x0,x1,x2,x3).
# ----------------------------------------------------------------------------
class UF:
    def __init__(self): self.p = {}
    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb: self.p[ra] = rb

def build_classes(d):
    """Return (canon, fixed): map each 4-tuple index to a class id after the
    idempotence + Siggers identity merges; 'fixed' maps class id -> value if it
    contains a diagonal (idempotent) cell."""
    uf = UF()
    idx = list(product(range(d), repeat=4))
    for t in idx:
        uf.find(t)
    # Siggers identity: s(a,r,e,a) == s(r,a,r,e)
    for a in range(d):
        for r in range(d):
            for e in range(d):
                uf.union((a, r, e, a), (r, a, r, e))
    # idempotence diagonal
    fixed = {}
    for v in range(d):
        c = uf.find((v, v, v, v))
        fixed[c] = v
    # class ids
    classes = {}
    for t in idx:
        classes[t] = uf.find(t)
    return classes, fixed

def siggers_search(d, relations, time_budget_nodes=5_000_000):
    """relations: list of sets of tuples (each a relation over domain d).
    Returns a dict describing whether an idempotent 4-ary Siggers polymorphism
    exists; if yes, returns one as a table."""
    classes, fixed = build_classes(d)
    reps = sorted(set(classes.values()), key=lambda c: (c not in fixed, str(c)))
    rep_index = {c: i for i, c in enumerate(reps)}
    nvar = len(reps)
    # domains
    dom = [set(range(d)) for _ in range(nvar)]
    for c, v in fixed.items():
        dom[rep_index[c]] = {v}

    # Build polymorphism constraints.  For each relation R (arity rr), for each
    # 4-tuple of rows (t0,t1,t2,t3) in R^4, the coordinates give rr cells; the
    # resulting rr-tuple of their values must lie in R.
    # Constraint = (tuple_of_var_indices, allowed_set).  Dedup.
    constraints = []
    seen = set()
    for R in relations:
        R = set(R)
        rows = list(R)
        if not rows:
            continue  # empty relation is vacuously preserved
        rr = len(rows[0])
        for combo in product(rows, repeat=4):
            cells = []
            for j in range(rr):
                t = (combo[0][j], combo[1][j], combo[2][j], combo[3][j])
                cells.append(rep_index[classes[t]])
            key = (tuple(cells), id(R))
            if key in seen:
                continue
            seen.add(key)
            constraints.append((tuple(cells), R))
    # index constraints by variable
    by_var = [[] for _ in range(nvar)]
    for ci, (cells, allowed) in enumerate(constraints):
        for v in set(cells):
            by_var[v].append(ci)

    assign = [None] * nvar
    nodes = [0]

    def consistent(ci):
        cells, allowed = constraints[ci]
        vals = []
        for v in cells:
            if assign[v] is None:
                return True  # not fully assigned yet
            vals.append(assign[v])
        return tuple(vals) in allowed

    def order_key(v):
        return len(dom[v])

    def backtrack(unassigned):
        nodes[0] += 1
        if nodes[0] > time_budget_nodes:
            raise TimeoutError
        if not unassigned:
            return True
        # MRV
        v = min(unassigned, key=order_key)
        rest = unassigned - {v}
        for val in sorted(dom[v]):
            assign[v] = val
            ok = all(consistent(ci) for ci in by_var[v])
            if ok:
                if backtrack(rest):
                    return True
            assign[v] = None
        return False

    # pre-assign fixed
    unassigned = set()
    for i in range(nvar):
        if len(dom[i]) == 1:
            assign[i] = next(iter(dom[i]))
        else:
            unassigned.add(i)
    # verify fixed don't already violate
    try:
        # initial check of fully-assigned constraints
        for ci in range(len(constraints)):
            if not consistent(ci):
                # a constraint fully assigned by idempotence alone is violated
                cells, allowed = constraints[ci]
                if all(assign[v] is not None for v in cells):
                    return {'exists': False, 'nodes': nodes[0], 'nvar': nvar,
                            'reason': 'idempotence forces violation'}
        found = backtrack(unassigned)
    except TimeoutError:
        return {'exists': None, 'nodes': nodes[0], 'nvar': nvar, 'reason': 'timeout'}
    out = {'exists': found, 'nodes': nodes[0], 'nvar': nvar}
    if found:
        table = {}
        for t, c in classes.items():
            table[t] = assign[rep_index[c]]
        out['table'] = table
    return out

# ----------------------------------------------------------------------------
# DECANTA's four idempotent Boolean closures, recomputed here independently.
# ----------------------------------------------------------------------------
def closed_under(R, op):
    R = set(R); rows = list(R)
    if op in ('meet', 'join'):
        k = 2
        f = (lambda a, b: tuple(x & y for x, y in zip(a, b))) if op == 'meet' \
            else (lambda a, b: tuple(x | y for x, y in zip(a, b)))
        return all(f(a, b) in R for a in rows for b in rows)
    k = 3
    if op == 'majority':
        f = lambda a, b, c: tuple((x & y) | (y & z) | (x & z) for x, y, z in zip(a, b, c))
    else:
        f = lambda a, b, c: tuple(x ^ y ^ z for x, y, z in zip(a, b, c))
    return all(f(a, b, c) in R for a in rows for b in rows for c in rows)

def taylor_signature(R):
    return {op for op in ('meet', 'join', 'majority', 'xor') if closed_under(R, op)}

def all_relations(arity):
    universe = list(product((0, 1), repeat=arity))
    N = len(universe)
    for mask in range(1, 1 << N):  # skip empty relation
        yield frozenset(universe[i] for i in range(N) if (mask >> i) & 1)

# ----------------------------------------------------------------------------
if __name__ == '__main__':
    print("=== Boolean (d=2): Siggers term  <=>  one of {meet,join,majority,xor} ===")
    print("Exhaustive over all non-empty relations of arity 1..3.\n")
    mism = []
    tested = 0
    for arity in (1, 2, 3):
        for R in all_relations(arity):
            sig = taylor_signature(R)
            res = siggers_search(2, [R])
            has_sig = len(sig) > 0
            has_sig_term = res['exists']
            tested += 1
            if has_sig != has_sig_term:
                mism.append((arity, sorted(R), sorted(sig), has_sig_term))
    print(f"  relations tested: {tested}")
    print(f"  mismatches between 'closed under one of 4' and 'Siggers exists': {len(mism)}")
    if mism:
        for m in mism[:10]:
            print("   ", m)
    else:
        print("  -> PERFECT AGREEMENT. For Boolean templates the Taylor/Siggers")
        print("     criterion is exactly DECANTA's four idempotent closures.")
    print("  (The constant signatures zero/one are NOT Taylor terms: they certify")
    print("   the 0-/1-valid classes, tractable only WITHOUT added constants.)\n")

    print("=== Domain 3: templates DECANTA's Boolean closures cannot classify ===\n")
    D3 = range(3)
    # 3-colouring: disequality relation (NP-complete -> expect NO Siggers)
    neq = {(a, b) for a in D3 for b in D3 if a != b}
    r = siggers_search(3, [neq])
    print(f"  3-COLOURING (x != y on {{0,1,2}}): Siggers exists = {r['exists']}  "
          f"(nodes={r['nodes']})  -- expected False (NP-complete)")

    # affine over Z_3: x+y+z = 0 (mod 3) -- Malcev, tractable -> expect Siggers
    aff = {(x, y, z) for x in D3 for y in D3 for z in D3 if (x + y + z) % 3 == 0}
    r = siggers_search(3, [aff])
    print(f"  AFFINE  x+y+z=0 mod 3        : Siggers exists = {r['exists']}  "
          f"(nodes={r['nodes']})  -- expected True (Malcev)")

    # a majority/semilattice template over {0,1,2}: the order relation x<=y
    leq = {(a, b) for a in D3 for b in D3 if a <= b}
    r = siggers_search(3, [leq])
    print(f"  ORDER  x <= y on {{0,1,2}}     : Siggers exists = {r['exists']}  "
          f"(nodes={r['nodes']})  -- expected True (min/max semilattice)")

    # betweenness-like NP-hard check: the 'not-all-equal over 3 values' NAE3 on d=3
    nae = {(a, b, c) for a in D3 for b in D3 for c in D3 if not (a == b == c)}
    r = siggers_search(3, [nae])
    print(f"  NAE on d=3 (not all equal)   : Siggers exists = {r['exists']}  "
          f"(nodes={r['nodes']})")

    print("\nInterpretation: the Siggers/Taylor test is the correct generalization")
    print("of DECANTA's closure check to non-Boolean domains (its stated priority 1).")
    print("It still does NOT give P=NP: it decides tractability of a FIXED finite")
    print("template; general SAT is not a fixed template, and a backdoor into a")
    print("Taylor subclass is large (Theorem 1).")
