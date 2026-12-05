#!/usr/bin/env python3
"""
INDEPENDENT verification of the DECANTA V7 arithmetic cardinality theorem.

Claim (V7 BASE_MATEMATICA, section 4):
  For an odd prime l not dividing N, let chi_l(N) = +1 if N is a nonzero
  quadratic residue mod l, -1 otherwise, and
      A_l = { a mod l : a^2 - N is a square mod l (including 0) }.
  Then |A_l| = (l + chi_l(N)) / 2.

We verify this by brute force over all odd primes l < 300 and all N in 1..5000
with gcd(N,l)=1, by DIRECTLY counting A_l and comparing to the formula.

We also sanity-check the CRT density statement: over the full unit group of
Z/MZ (M = product of such primes), the surviving fraction equals
  prod_i (l_i + chi_i)/(2 l_i),
by direct enumeration for a small modulus.

No DECANTA code imported.
"""
def legendre(a, p):
    """Legendre symbol (a/p) for odd prime p, via Euler's criterion."""
    a %= p
    if a == 0:
        return 0
    r = pow(a, (p - 1) // 2, p)
    return 1 if r == 1 else -1

def squares_mod(p):
    return {(x * x) % p for x in range(p)}

def count_A(l, N):
    sq = squares_mod(l)
    return sum(1 for a in range(l) if ((a * a - N) % l) in sq)

def primes_up_to(n):
    sieve = [True] * (n + 1)
    sieve[0:2] = [False, False]
    for i in range(2, int(n**0.5) + 1):
        if sieve[i]:
            for j in range(i * i, n + 1, i):
                sieve[j] = False
    return [i for i in range(2, n + 1) if sieve[i]]

def verify_cardinality():
    odd_primes = [p for p in primes_up_to(300) if p > 2]
    checks = 0
    fails = []
    for l in odd_primes:
        for N in range(1, 5001):
            if N % l == 0:
                continue
            chi = legendre(N, l)
            expected = (l + chi) // 2
            got = count_A(l, N)
            checks += 1
            if got != expected or (l + chi) % 2 != 0:
                fails.append((l, N, chi, expected, got))
    return checks, fails

def verify_crt_density():
    """Full-unit-group density over Z/MZ for M = 3*5*7*11*13, N coprime to M."""
    primes = [3, 5, 7, 11, 13]
    M = 1
    for p in primes:
        M *= p
    # choose an N coprime to M
    import math
    results = []
    for N in (2, 4, 8, 16, 1009, 9973):
        if math.gcd(N, M) != 1:
            continue
        # direct: residues a in [0,M) that survive all filters simultaneously
        per_prime_sets = []
        for p in primes:
            sq = squares_mod(p)
            per_prime_sets.append({a % p for a in range(p) if ((a * a - N) % p) in sq})
        survive = 0
        for a in range(M):
            if all((a % p) in per_prime_sets[i] for i, p in enumerate(primes)):
                survive += 1
        predicted = 1
        for p in primes:
            predicted *= (p + legendre(N, p)) // 2
        results.append((N, survive, predicted, survive == predicted))
    return M, results

if __name__ == '__main__':
    print("=== V7 cardinality theorem |A_l| = (l + chi_l(N))/2 ===")
    checks, fails = verify_cardinality()
    print(f"  checks (odd primes l<300 x N in 1..5000, gcd=1): {checks}")
    print(f"  failures: {len(fails)}")
    if fails:
        print("  first failures:", fails[:5])
    assert not fails
    print("  -> CONFIRMED on all tested (l,N).")

    print("\n=== V7 CRT product density (direct enumeration) ===")
    M, results = verify_crt_density()
    print(f"  M = 3*5*7*11*13 = {M}")
    for N, survive, predicted, ok in results:
        print(f"  N={N:5d}: surviving units = {survive:4d},  "
              f"prod (l+chi)/2 = {predicted:4d},  match={ok}")
    assert all(ok for *_, ok in results)
    print("  -> CONFIRMED: surviving count equals the product formula exactly.")
    print("\nNote: this is an exact count over the FULL residue system mod M.")
    print("It is NOT an exact count over an arbitrary integer window, and does")
    print("NOT yield polynomial-time factoring (module and class count grow).")
