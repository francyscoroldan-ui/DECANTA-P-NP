"""
Portable, exact-rational UNSAT certificates via LP infeasibility (Farkas' lemma).

Certificate: a nonnegative rational vector y.  For a system  A x >= b  it
certifies INFEASIBILITY over R (hence over {0,1}) when
    y >= 0 ,   y^T A = 0 ,   y^T b > 0 .
Proof: for any x,  (y^T A) x = 0, yet y^T(Ax) >= y^T b > 0 -- contradiction.
The check is O(nnz) and needs no knowledge of how y was found -> PORTABLE.

Finder: Fourier-Motzkin elimination with certificate tracking (exact Fraction).
Each row carries the nonnegative multiplier combination of original rows that
produced it; an all-zero row with positive rhs is 0 >= positive, and its stored
combination is the Farkas vector.  Rows are normalized to coprime integers by a
POSITIVE scale (keeps the half-space and keeps the certificate valid) and
deduplicated; a row-count cap makes the finder decline rather than blow up
(declining never emits a false certificate -- soundness is preserved).
"""
from fractions import Fraction as F
from math import gcd

def verify_farkas(A, b, y):
    """Standalone portable checker: True iff y>=0, y^T A == 0, y^T b > 0."""
    m = len(A)
    if m == 0 or len(y) != m or len(b) != m:
        return False
    if any(F(v) < 0 for v in y):
        return False
    ncol = len(A[0])
    if any(len(row) != ncol for row in A):
        return False
    for j in range(ncol):
        if sum(F(y[i]) * F(A[i][j]) for i in range(m)) != 0:
            return False
    return sum(F(y[i]) * F(b[i]) for i in range(m)) > 0

def _norm(coeffs, rhs, cert):
    """Scale (coeffs,rhs,cert) by a positive rational so coeffs+rhs are coprime
    integers.  Positive scale preserves the inequality direction and keeps
    cert^T[A|b] == (coeffs,rhs)."""
    vals = list(coeffs) + [rhs]
    # common denominator
    L = 1
    for v in vals:
        L = L * v.denominator // gcd(L, v.denominator)
    ints = [int(v * L) for v in vals]
    g = 0
    for v in ints:
        g = gcd(g, abs(v))
    if g == 0:
        return tuple(coeffs), rhs, cert  # all-zero coeffs & rhs=0: leave as is
    scale = F(L, g)  # positive
    coeffs2 = tuple(c * scale for c in coeffs)
    rhs2 = rhs * scale
    cert2 = [c * scale for c in cert]
    return coeffs2, rhs2, cert2

def fourier_motzkin_cert(A, b, max_rows=20000):
    """Decide feasibility of { x in R^n : A x >= b }.
    Returns (feasible, y) where:
       feasible True  -> system feasible, y None
       feasible False -> infeasible, y a Farkas vector (verify_farkas True)
       feasible None  -> finder declined (row cap hit); no claim either way."""
    m = len(A); n = len(A[0]) if A else 0
    rows = []
    seen = set()
    def add(coeffs, rhs, cert, bucket):
        coeffs, rhs, cert = _norm(coeffs, rhs, cert)
        key = (coeffs, rhs)
        if key in seen:
            return
        seen.add(key); bucket.append((coeffs, rhs, cert))
    for i in range(m):
        cert = [F(0)] * m; cert[i] = F(1)
        add(tuple(F(v) for v in A[i]), F(b[i]), cert, rows)
    def scan(rows):
        for coeffs, rhs, cert in rows:
            if all(c == 0 for c in coeffs) and rhs > 0:
                return cert
        return None
    c = scan(rows)
    if c is not None:
        return False, c
    for k in range(n):
        pos = [r for r in rows if r[0][k] > 0]
        neg = [r for r in rows if r[0][k] < 0]
        zer = [r for r in rows if r[0][k] == 0]
        new = []; seen = set()
        for r in zer:
            add(r[0], r[1], r[2], new)
        for cp, rp, certp in pos:
            ak = cp[k]
            for cn, rn, certn in neg:
                bk = -cn[k]
                wp = F(1) / ak; wn = F(1) / bk
                coeffs = tuple(wp * cp[j] + wn * cn[j] for j in range(n))
                rhs = wp * rp + wn * rn
                cert = [wp * certp[i] + wn * certn[i] for i in range(m)]
                add(coeffs, rhs, cert, new)
                if len(new) > max_rows:
                    return None, None
        rows = new
        c = scan(rows)
        if c is not None:
            return False, c
    return True, None

def cnf_to_ineqs(n, clauses):
    """LP relaxation of a CNF over x_1..x_n in [0,1], in '>=' form.
    Clause: sum_pos x_i - sum_neg x_i >= 1 - |neg|; plus 0<=x_i<=1."""
    A = []; b = []
    for c in clauses:
        row = [F(0)] * n; rhs = F(1)
        for lit in c:
            v = abs(lit) - 1
            if lit > 0: row[v] += 1
            else: row[v] += -1; rhs += -1
        A.append(row); b.append(rhs)
    for v in range(n):
        e = [F(0)] * n; e[v] = F(1);  A.append(e); b.append(F(0))
        e = [F(0)] * n; e[v] = F(-1); A.append(e); b.append(F(-1))
    return A, b

if __name__ == "__main__":
    A = [[F(1)], [F(-1)]]; b = [F(1), F(0)]
    feas, y = fourier_motzkin_cert(A, b)
    print("infeasible x>=1,x<=0:", feas, "cert", y, "verify", verify_farkas(A, b, y))
    print("feasible x>=0:", fourier_motzkin_cert([[F(1)]], [F(0)])[0])
