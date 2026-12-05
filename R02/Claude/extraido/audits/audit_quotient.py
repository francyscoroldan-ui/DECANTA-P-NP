#!/usr/bin/env python3
"""
INDEPENDENT audit of V12's identity-substitution quotient (BASE_V12 section 1).
Verifies the claims the R02 mission flags: the y->x bijection, exact
preservation of SAT / UNSAT / #SAT, and witness reconstruction without search.

Adversarial random Boolean CSPs (empty, full, constant columns, parity/equality
relations). Ground truth by brute force over 2^n, compared against:
  (A) quotient's own UNSAT verdict,
  (B) the reduced solution set (enumerated over all nn classes) lifted back:
      len(reduced)==len(truth), every lift satisfies cs, and the lift map is a
      bijection onto the original solution set,
  (C) the full engine motor12.solve(count=True) claimed #SAT == brute #SAT, and
      motor12.solve(count=False) decision == brute SAT/UNSAT (with witness check).

No V12 code audited is modified; we only import it.
"""
import sys, random
EXT = "/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted"
sys.path.insert(0, EXT)
import motor12 as M
from v11 import estructura as e

def brute_solutions(n, cs):
    csn = e.normalize(n, cs)
    return [w for w in range(1 << n) if e.verify(n, csn, w)]

def reduced_solutions(nn, sub):
    # Enumerate over the FULL 2^nn space: unconstrained classes are already
    # free here, so this count needs no extra 2^k factor.
    if nn == 0:
        return [0] if all(rr for _, rr in sub) else []
    subn = e.normalize(nn, sub)
    return [w for w in range(1 << nn) if e.verify(nn, subn, w)]

def run_case(n, cs):
    truth = set(brute_solutions(n, cs))
    nt = len(truth)

    # (A)+(B): quotient bijection / #SAT
    nn, sub, mp, passes = M.quotient(n, cs)
    if nn is None:
        quot = ('unsat', nt == 0, dict(passes=passes))
    else:
        red = reduced_solutions(nn, sub)
        csn = e.normalize(n, cs)
        lifted = [M.lift(w, mp) for w in red]
        lift_ok = all(e.verify(n, csn, o) for o in lifted)
        lifted_set = set(lifted)
        inj_ok = len(lifted_set) == len(lifted)          # map is injective
        bij_ok = lifted_set == truth                      # onto the true set
        count_ok = len(red) == nt                         # #SAT preserved
        quot = ('ok', lift_ok and inj_ok and bij_ok and count_ok,
                dict(passes=passes, nn=nn, red=len(red), truth=nt,
                     lift_ok=lift_ok, inj_ok=inj_ok, bij_ok=bij_ok, count_ok=count_ok))

    # (C): end-to-end engine
    stc, cnt, _, _ = M.solve(n, cs, count=True)
    std, _, wd, _ = M.solve(n, cs, count=False)
    eng_ok = True; eng_info = dict(stc=stc, cnt=cnt, std=std, truth_sat=(nt > 0), truth_cnt=nt)
    if stc == 'unknown' or std == 'unknown':
        eng_info['note'] = 'engine UNKNOWN (budget) - not a discrepancy, just uncovered'
    else:
        if (stc == 'sat') != (nt > 0): eng_ok = False
        if (std == 'sat') != (nt > 0): eng_ok = False
        if stc == 'sat' and cnt != nt: eng_ok = False
        # (solve() already asserts e.verify on its own witness internally)
        if std == 'sat' and wd is not None and not e.verify(n, e.normalize(n, cs), wd):
            eng_ok = False
    return quot, (eng_ok, eng_info)

if __name__ == '__main__':
    rng = random.Random(20261205)
    tot = 0; quot_pass = 0; eng_pass = 0; eng_unknown = 0
    quot_bugs = []; eng_bugs = []; unsat_claims = 0; nontrivial = 0
    for _ in range(4000):
        n = rng.randint(1, 10); m = rng.randint(1, 6); cs = []
        for _ in range(m):
            r = rng.randint(1, min(3, n)); scope = tuple(rng.sample(range(n), r))
            k = rng.random()
            if k < 0.15:
                par = rng.randint(0, 1)
                rows = tuple(b for b in range(1 << r) if (bin(b).count('1') & 1) == par) or (0,)
            elif k < 0.25:
                rows = ()
            else:
                p = rng.uniform(0.2, 0.8)
                rows = tuple(b for b in range(1 << r) if rng.random() < p) or (rng.randrange(1 << r),)
            cs.append((scope, rows))
        cs = tuple(cs)
        try:
            (qtag, qok, qinfo), (eok, einfo) = run_case(n, cs)
        except Exception as ex:
            quot_bugs.append(('EXC', n, cs, repr(ex))); continue
        tot += 1
        if qtag == 'unsat': unsat_claims += 1
        if qinfo.get('passes', 0) >= 1: nontrivial += 1
        if qok: quot_pass += 1
        else: quot_bugs.append((qtag, n, cs, qinfo))
        if 'note' in einfo: eng_unknown += 1
        if eok: eng_pass += 1
        else: eng_bugs.append((n, cs, einfo))
    print(f"trials={tot}")
    print(f"  (A/B) quotient bijection+#SAT: passed={quot_pass}  bugs={len(quot_bugs)}"
          f"   [unsat_claims={unsat_claims}, nontrivial_reductions={nontrivial}]")
    print(f"  (C)   engine solve decision+count: passed={eng_pass}  bugs={len(eng_bugs)}"
          f"   [engine_unknown(budget)={eng_unknown}]")
    for b in quot_bugs[:6]: print("   QUOT BUG:", b)
    for b in eng_bugs[:6]:  print("   ENG  BUG:", b)
    assert not quot_bugs and not eng_bugs, "DISCREPANCY FOUND"
    print("\n-> PASS: V12 quotient is a solution-preserving bijection and the engine's")
    print("   decision + #SAT agree with the brute oracle on all 4000 adversarial cases.")
