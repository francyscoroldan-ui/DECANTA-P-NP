#!/usr/bin/env python3
"""Independent audit of §4 modular.py: image_size / analyze.
Brute oracle over Z_q^n for #solutions of Hx=b (mod q) and solvability.
Stresses composite q (4,6,8,9,12) where gcd/SNF structure matters."""
import sys, random, itertools
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted")
import modular

def brute(H, b, q):
    m = len(H); n = len(H[0]) if H else 0
    cnt = 0; feasible = False
    for x in itertools.product(range(q), repeat=n):
        if all(sum(H[i][j]*x[j] for j in range(n)) % q == b[i] % q for i in range(m)):
            cnt += 1; feasible = True
    return feasible, cnt

if __name__ == "__main__":
    rng = random.Random(404)
    tot = 0; ok = 0; bugs = []
    width_int = 0; width_bad = 0
    for _ in range(3000):
        q = rng.choice([2,3,4,5,6,8,9,12])
        m = rng.randint(1,4); n = rng.randint(1,4)
        H = [[rng.randrange(q) for _ in range(n)] for _ in range(m)]
        b = [rng.randrange(q) for _ in range(m)]
        feas, cnt = brute(H, b, q)
        res = modular.analyze(H, b, q, cut=rng.randint(0,n), n=n)
        tot += 1
        good = (res['compatible'] == feas) and (res['count'] == cnt)
        # width sanity: non-negative integer
        w = res['width']
        if isinstance(w, int) and w >= 0: width_int += 1
        else: width_bad += 1
        if good: ok += 1
        else: bugs.append((q, H, b, res, dict(feas=feas, cnt=cnt)))
    print(f"modular audit: trials={tot} passed(count+compat)={ok} bugs={len(bugs)}")
    print(f"  width field: nonneg-int={width_int} bad={width_bad}")
    for bug in bugs[:6]: print("   BUG:", bug)
    assert not bugs, "modular.py discrepancy"
    print("-> image_size/analyze: #sol=q^n/|M| and compatibility exact on all 3000 (q incl. 4,6,8,9,12).")
