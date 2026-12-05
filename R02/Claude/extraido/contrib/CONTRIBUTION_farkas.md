# A portable, exact-rational Farkas UNSAT certificate, with a proven separation

**Author:** independent Round-2 auditor (DECANTA V12), José Francisco Roldán program.
**Status of claims:** Theorems 1–2 *proved* (and machine-verified); Theorem 3 *proved*
(separation, constructive + machine-verified). Nothing here claims P=NP or a universal
decision procedure. The method is deliberately specialized; its failure boundary is
part of the result.

This addresses the one gap BASE_V12 names explicitly for its UNSAT answers:
*"sus respuestas UNSAT todavía no incluyen un certificado portátil independiente de los
kernels."* It also decides pigeonhole instances (≥5–6 holes) that V12 returns UNKNOWN on.

---

## 1. Definitions

Let a constraint system be `A x ≥ b` with `A ∈ Q^{m×k}`, `b ∈ Q^m`, `x ∈ R^k`.

**Portable certificate.** A vector `y ∈ Q^m` with
```
    y ≥ 0 ,    yᵀA = 0 (the zero row vector) ,    yᵀb > 0 .
```
It is *portable* and *kernel-independent*: verification is a single pass computing `yᵀA`
and `yᵀb` in `O(nnz(A))` exact-rational operations (`verify_farkas`), needing no knowledge
of how `y` was produced, nor of the solver, heuristics, or search that found it.

**LP relaxation of a CNF.** Variables `x_1..x_n ∈ [0,1]`. A clause `C` contributes
`Σ_{v∈C⁺} x_v − Σ_{v∈C⁻} x_v ≥ 1 − |C⁻|` (i.e. `Σ_{pos} x + Σ_{neg}(1−x) ≥ 1`), plus the
box rows `x_v ≥ 0` and `−x_v ≥ −1`. Every Boolean model of the CNF satisfies these rows,
so the LP is a genuine relaxation.

**AMO (at-most-one) closure.** Build the conflict graph on variables whose edge set is the
negative 2-clauses `(¬a ∨ ¬b)`. For a clique `S` of this graph, every Boolean model with the
pairwise AMO clauses has at most one `x_v=1`, `v∈S`; hence the *aggregate cut*
`Σ_{v∈S} x_v ≤ 1` (row `−Σ_{v∈S} x_v ≥ −1`) is a valid inequality — it removes no Boolean
model, only fractional points. We add one aggregate per clique found by a greedy clique
partition (polynomial; on structured instances such as pigeonhole it recovers the natural
cliques exactly).

---

## 2. Theorem 1 (Soundness — unconditional)

> If a portable certificate `y` exists for `A x ≥ b`, then the system has no real solution,
> and *a fortiori* no Boolean solution of any CNF/relaxation it came from.

**Proof.** Suppose `x` satisfies `A x ≥ b`. Since `y ≥ 0`, taking the nonnegative combination
of the rows preserves the inequality: `yᵀ(Ax) ≥ yᵀb`. But `yᵀ(Ax) = (yᵀA)x = 0·x = 0`. Hence
`0 ≥ yᵀb > 0`, a contradiction. So no real `x` exists. Because every Boolean model of the CNF
(resp. of the AMO-augmented system, by validity of AMO cuts) satisfies `Ax ≥ b`, there is no
Boolean model either. ∎

This is exactly the "easy" direction of Farkas' lemma / LP duality (Farkas 1902); the
contribution is not the lemma but its use as a *transparent, portable, exact* UNSAT object for
CNF/CSP, and the separation of §4.

**Machine check.** `test_soundness.py`: 2500 random CNF (n≤4). The finder certified UNSAT on
802 instances, **0** of them satisfiable, **0** verify failures; it caught 802/817 of the
UNSAT instances. (The 15 misses are parity/pigeonhole-type — see §4.)

---

## 3. Theorem 2 (Pigeonhole, decided with an explicit portable certificate)

> For all integers `m > n ≥ 1`, the AMO-closed LP relaxation of `PHP_{m,n}` (m pigeons, n
> holes, pigeon axioms + pairwise hole clauses) is infeasible, and
> ```
>     y = 1 on each of the m pigeon axioms,
>         1 on each of the n aggregate hole cuts  (Σ_i x_{i,j} ≤ 1),
>         0 elsewhere
> ```
> is a portable certificate with `yᵀb = m − n > 0`. Thus `PHP_{m,n}` is UNSAT, with a proof of
> size `O(mn)` that is checkable in `O(mn)` exact operations.

**Proof.** Column of variable `x_{i,j}` in `yᵀA`: it appears with coefficient `+1` in pigeon
axiom `i` (whose row is `Σ_j x_{i,j} ≥ 1`) and `−1` in the aggregate cut of hole `j`
(row `−Σ_i x_{i,j} ≥ −1`); box rows carry `y=0`. So the column sum is `1·(+1)+1·(−1)=0`;
this holds for every variable, giving `yᵀA = 0`. The right-hand side: `m` pigeon rows with
`b=1` and `n` hole cuts with `b=−1`, so `yᵀb = m·1 + n·(−1) = m−n > 0`. By Theorem 1 the system
is infeasible; the aggregate cuts are valid, so `PHP_{m,n}` is UNSAT. ∎

**Machine check.** `php_separation.py` verifies this `y` with `verify_farkas` for `n = 2..8`
(i.e. `PHP_{3,2}..PHP_{9,8}`) and for general shapes `(m,n) ∈ {(5,2),(7,3),(10,4),(13,6),(20,9)}`;
all `yᵀb = m−n`.

**Contrast (`php_contrast.py`, budget `max_nodes=512` as in `validar12`):**

| holes h | V12 `motor12.solve` | Farkas certificate | repaired DPLL baseline |
|---|---|---|---|
| 2 | unsat (1 node) | UNSAT verified (23 rows, 0.2 ms) | UNSAT (1 dec) |
| 3 | unsat (5 nodes) | UNSAT verified (49 rows, 0.8 ms) | UNSAT (5 dec) |
| 4 | unsat (23 nodes) | UNSAT verified (89 rows, 2.4 ms) | UNSAT (23 dec) |
| 5 | unsat (119 nodes) | UNSAT verified (146 rows, 5.7 ms) | UNSAT (119 dec) |
| 6 | **unknown (512-node budget hit)** | **UNSAT verified (223 rows, 12 ms)** | UNSAT (719 dec) |

V12's search routes and DPLL both show the resolution blow-up (node counts 1,5,23,119,…; cf.
Haken 1985, exponential resolution lower bound for PHP). The Farkas route is polynomial and
its proof is independently checkable. This is the concrete realization of the "portable UNSAT
certificate" line in BASE_V12 §6, and it decides exactly the instances V12 leaves UNKNOWN.

---

## 4. Theorem 3 (Separation — where the transformation fails, and the controlling measure)

**(a) The base (pairwise) encoding cannot certify pigeonhole.** For `n ≥ 2`, the point
`x_{i,j} = 1/n` satisfies the base LP of `PHP_{n+1,n}`: pigeon rows give `Σ_j 1/n = 1 ≥ 1`;
pairwise hole rows give `1/n + 1/n = 2/n ≤ 1`; box trivially. A feasible LP has **no** Farkas
certificate (Farkas' lemma, the exclusive-or). So the certificate of Theorem 2 genuinely
requires the AMO closure — the aggregate cut is what is infeasible, not the raw encoding.
*(Machine-verified for n=2..7.)*

**(b) Pure 3-SAT is outside the method entirely.** For any CNF all of whose clauses have width
`≥ 2`, the point `x ≡ 1/2` gives every clause LP value `(width)/2 ≥ 1`; width-3 CNF has no
negative 2-clauses, hence no AMO cliques, so `x ≡ 1/2` is feasible for the **AMO-closed** LP
too. Therefore **no Farkas certificate exists for any 3-SAT instance, SAT or UNSAT.**
*(Machine-verified: 40 random 3-SAT at ratio 4.267, n=20, 11 of them UNSAT by DPLL — `x=1/2`
feasible in all 40.)* UNSAT 3-SAT near threshold needs resolution/search, with exponential
lower bounds in general.

**(c) Parity (Tseitin) is incomparable.** Take Tseitin on `K₄` with odd total charge: UNSAT
by the handshake/parity argument (machine-verified UNSAT by brute force). Every vertex has
degree 3, so all clauses have width 3 and there are no negative 2-clauses; `x ≡ 1/2` satisfies
the AMO-closed LP. Hence LP/Farkas **cannot** certify it. Yet Tseitin is decided in polynomial
time by Gaussian elimination over GF(2) — the affine/parity route that V12's quotient and V11's
`estructura` already implement. Conversely that GF(2) route cannot certify pigeonhole (PHP is
not an affine language). The two certificate systems are **incomparable**.

**Controlling measure (answer to MISION_R02 item 5).** The method certifies UNSAT **iff** the
AMO-closed LP is infeasible, i.e. iff a nonnegative rational combination of {clause
relaxations, box rows, AMO/clique cuts} yields `0 ≥ positive`. Its power comes precisely from
**unit clauses and AMO-cliques of size ≥ 3** (where `x≡1/2` is violated: a size-`s` AMO cut
has value `s/2 > 1` for `s ≥ 3`); it is blind wherever a fractional point such as `x≡1/2`
(width-≥2, clique-free) or `x≡1/n` (base pigeonhole) survives. This is a *measure on the
instance*, not on a particular solver: it predicts success/failure independently of search
order or node budget — unlike "UNKNOWN under a node cap", which is a statement about effort,
not about the instance.

---

## 5. Relation to prior work (no priority claimed; primary sources)

- **Farkas' lemma / LP duality** — J. Farkas, *Über die Theorie der einfachen Ungleichungen*,
  1902. Theorem 1 is its easy direction.
- **Pigeonhole has polynomial-size cutting-plane refutations** — W. Cook, C. Coullard, Gy.
  Turán, *On the complexity of cutting-plane proofs*, Discrete Appl. Math. 1987. Our AMO/clique
  cut is a transparent special case (a valid clique inequality, added structurally rather than
  derived by Chvátal–Gomory rounding); the novelty here is only the *portable exact certificate
  object* and the separation analysis, not the fact that PHP is CP-easy.
- **Resolution needs exponential size for PHP** — A. Haken, *The intractability of resolution*,
  Theoret. Comput. Sci. 1985. Explains V12's and DPLL's node blow-up.
- **Tseitin needs exponential resolution on expanders; decided by GF(2)** — G. Tseitin 1968;
  A. Urquhart, *Hard examples for resolution*, J. ACM 1987; Ben-Sasson–Wigderson 2001.

## 6. Honest limitations

1. Soundness is unconditional; **completeness is only over the AMO-closed-LP-infeasible class**.
   Non-existence of a certificate says nothing about satisfiability.
2. Maximum-clique (hence optimal AMO closure) is NP-hard in general; the greedy partition is
   polynomial but may miss cliques. The poly-time decision claim is for the class where the AMO
   structure is exposed by the encoding (standard pigeonhole, any AMO-aware encoder).
3. The method does **not** scale to all UNSAT: §4(b),(c) exhibit infinite families (3-SAT,
   Tseitin) it provably cannot touch. It is a specialized certificate, complementary to V12's
   GF(2) and Schaefer routes — their union is strictly larger than any one, but still far from
   all of coNP.
4. No claim about P vs NP is made or implied.
