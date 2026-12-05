#!/usr/bin/env python3
"""Soundness + coverage of the Farkas certificate on random small CNF.
Invariant (MUST): never certify a satisfiable instance; every emitted cert
passes verify_farkas and the instance is truly UNSAT."""
import sys, random
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/contrib")
import farkas

def brute_sat(n, clauses):
    for w in range(1 << n):
        if all(any(((w >> (abs(l)-1)) & 1) == (l > 0) for l in c) for c in clauses):
            return True
    return False

if __name__ == "__main__":
    rng = random.Random(9001)
    tot=0; certified=0; sound_viol=0; verify_fail=0; declined=0
    unsat_total=0; unsat_caught=0; sat_total=0
    for _ in range(2500):
        n = rng.randint(2, 4); m = rng.randint(1, 3*n)
        clauses=[]
        for _ in range(m):
            k = rng.randint(1,3); vs=rng.sample(range(1,n+1), min(k,n))
            clauses.append([v if rng.random()<.5 else -v for v in vs])
        A,b = farkas.cnf_to_ineqs(n, clauses)
        feas,y = farkas.fourier_motzkin_cert(A,b,max_rows=4000)
        sat = brute_sat(n, clauses)
        tot+=1; unsat_total += (0 if sat else 1); sat_total += (1 if sat else 0)
        if feas is None:
            declined+=1; continue
        if feas is False:
            certified+=1
            if sat: sound_viol+=1
            if not farkas.verify_farkas(A,b,y): verify_fail+=1
            if not sat: unsat_caught+=1
        # feas True -> no UNSAT claim (LP feasible)
    print(f"random CNF: trials={tot}  certified_UNSAT={certified}  declined(cap)={declined}")
    print(f"  SOUNDNESS violations (cert on SAT): {sound_viol}   [MUST be 0]")
    print(f"  verify_farkas failures            : {verify_fail}   [MUST be 0]")
    print(f"  coverage of UNSAT by base LP      : {unsat_caught}/{unsat_total}")
    print(f"  (sat_total={sat_total})")
    assert sound_viol==0 and verify_fail==0, "SOUNDNESS FAILURE"
    print("-> SOUND: base-LP Farkas never certified a SAT instance; all certs verified.")
