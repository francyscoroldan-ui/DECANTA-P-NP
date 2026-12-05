#!/usr/bin/env python3
"""Independent check of DECANTA V11 energia.solve against brute-force minimum."""
import sys, random, itertools
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/code/v11")
import energia

def brute(unary, pairs):
    n = len(unary); best = None; arg = None
    for x in itertools.product((0,1), repeat=n):
        v = sum(unary[i][x[i]] for i in range(n))
        v += sum(a[2*x[u]+x[v]] for u,v,a in pairs)
        if best is None or v < best: best = v; arg = x
    return best

rnd = random.Random(7)
checks = 0; fails = 0; unknown = 0
for trial in range(2000):
    n = rnd.randint(2, 9)
    unary = [(rnd.randint(-5,5), rnd.randint(-5,5)) for _ in range(n)]
    pairs = []
    for u in range(n):
        for v in range(u+1, n):
            if rnd.random() < 0.5:
                a = tuple(rnd.randint(-5,5) for _ in range(4))  # E00,E01,E10,E11
                pairs.append((u, v, a))
    bf = brute(unary, pairs)
    val, wit, info = energia.solve(unary, pairs, k=2)
    checks += 1
    if info['status'] != 'ok':
        unknown += 1
        continue
    if val != bf:
        fails += 1
        if fails <= 3:
            print("MISMATCH", n, "got", val, "brute", bf)
print(f"energy checks={checks} exact_matches={checks-fails-unknown} unknown(cut>k)={unknown} MISMATCHES={fails}")
assert fails == 0, "energy engine disagreed with brute force!"
print("-> energia.solve agrees with brute force on all decided instances (k=2 cut budget).")
