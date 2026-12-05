#!/usr/bin/env python3
"""Honest boundary of the LP/Farkas method (mission: not a universal solution).
Theorem (verified): for ANY pure 3-SAT instance, x=1/2 satisfies the AMO-closed
LP relaxation (every width-3 clause has value 3/2>=1; width-3 => no negative
2-clauses => no AMO cliques). Hence NO Farkas certificate exists for 3-SAT,
whether SAT or UNSAT. The method's power comes from units and AMO-cliques of
size>=3, NOT from width-3 structure."""
import sys, random
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/contrib")
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted/correcciones_claude")
from fractions import Fraction as F
import farkas, php_separation as PS
import proof_complexity as PC

def rand_3sat(n, m, rng):
    cl=[]
    for _ in range(m):
        vs=rng.sample(range(1,n+1),3)
        cl.append([v if rng.random()<.5 else -v for v in vs])
    return cl

rng=random.Random(4267)
n=20; ratio=4.267; m=round(ratio*n)
unsat_found=0; half_feasible=0; cert_found=0; checked=0
for t in range(40):
    cl=rand_3sat(n,m,rng)
    # decide with repaired DPLL baseline (reliable oracle)
    res=PC.DPLL(n,cl).solve(node_cap=2_000_000)
    if res is None:  # cap: skip
        continue
    checked+=1
    if res is False:
        unsat_found+=1
    # build AMO-closed LP and test x=1/2
    A,b,cliques,cuts=PS.build_amo_lp(n,cl)
    xhalf=[F(1,2)]*n
    feas_half=all(sum(A[i][j]*xhalf[j] for j in range(n))>=b[i] for i in range(len(A)))
    if feas_half: half_feasible+=1
    # (we do NOT run FM here; x=1/2 feasibility already PROVES no cert can exist)
print(f"random 3-SAT n={n}, m={m} (ratio {ratio}): decided={checked}, of which UNSAT={unsat_found}")
print(f"  x=1/2 feasible in AMO-closed LP: {half_feasible}/{checked}  (AMO cliques always 0 for 3-SAT)")
print(f"  => NO Farkas certificate exists for ANY of them (feasible LP point exhibited).")
assert half_feasible==checked
print("-> Proven boundary: LP/Farkas is powerless on pure 3-SAT; UNSAT there needs")
print("   resolution/search (exp. lower bounds) -- the method is specialized, not universal.")
