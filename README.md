# Erdős problem #123 — exact d-completeness thresholds for six triples

Author: David Balsa <davidbp87@gmail.com>
Date: 2026-12-26
Status: finite partial advance (exact finite thresholds). This is
**not** a solution of Erdős problem #123 and is not prize-eligible.
Not peer reviewed.

## Exact claim

For pairwise coprime a<b<c let theta(a,b,c) be the largest positive
integer that is NOT a sum of distinct monomials a^i b^j c^k
(i,j,k >= 0) forming a divisibility antichain (no summand divides
another). Then

    (a,b,c)    theta   non-representable positive integers
    (2,5,7)       31   3, 6, 31
    (2,5,11)      34   3, 6, 12, 17, 23, 34
    (3,5,7)      185   19 values, 137 values, listed in results.json
    (3,5,11)     407   58 values, 137 values, listed in results.json
    (2,7,11)     217   20 values, 137 values, listed in results.json
    (3,7,11)      1109   137 values, listed in results.json

In particular every integer > theta(a,b,c) is such an antichain sum
for these six triples, and theta itself is not.

## Relation to the problem and prior work (declared honestly)

Erdős problem #123 (Erdős–Lewin) asked whether {a^i b^j c^k} is
d-complete for every pairwise coprime a,b,c > 1, i.e. whether every
large integer is an antichain sum of distinct monomials. The general
question has been resolved affirmatively in 2026 (GPT 5.6 prompted by
Snyder; Lean formalization by Alexeev, as recorded on the problem
page), after partial families by Erdős–Lewin (1996: (3,5,7) and
(2,5,c), c in {7,11,13,17,19}), Ma–Chen (2016) and Chen–Yu (2023).
Those results are asymptotic ("every large integer") and do not give
the exact threshold theta. This package computes theta exactly for
six small triples; it does not reprove d-completeness in general and
says nothing about other triples.

Novelty check (2026-12-26, before computing): no table of exact
theta(a,b,c) values was located in OEIS, in Erdős Problem a Day
submissions, or in Zenodo/DataCite/web searches for December 2026
claims. "Not located" is a search result, not a proof of absence; no
claim of absolute bibliographic novelty is made. The problem is not
untouched territory.

## Method and certificate

For each triple, CP-SAT (OR-Tools) originally decided
representability of every n = 1..LIM (LIM = 2000, and 4000 for
(3,7,11)): binary variables for monomials <= n, sum = n, and
x_u + x_v <= 1 for every comparable pair u | v. Explicit
representations were stored for all n in [L, aL) (L = LIM/a).

**Correction (2026-12-27, Erdős Problem a Day review 3u1hwx).** The
scaling step originally used to finish the proof was wrong: writing
n = a^t * m with m in [L, aL) requires a^t | n, which need not hold.
It is replaced by the reviewer's induction, made effective as
follows. Explicit antichain representations for every theta < n <= N0
are stored in `base_reps.json` (found by MILP for theta < n < L and by
the recursion below above L; checked literally, without a solver, by
`verify.py`), where (K, N0) per triple is: (2,5,7): (2, 2000);
(2,5,11): (1, 2000); (3,5,7): (4, 1998); (3,5,11): (3, 3007);
(2,7,11): (3, 2000); (3,7,11): (3, 11716). For n > N0, strong
induction: if a | n, multiply a representation of n/a (which exceeds
theta, as N0 > a*theta) by a — distinct monomials, still an
antichain. If a does not divide n (a is prime, so gcd(n,a) = 1),
choose a monomial u = b^j c^k with k <= K, u = n (mod a) and
n/(a+1) < u <= n - a(theta+1), and add u to a times a representation
of m = (n-u)/a (theta < m < n, so representable by the induction
hypothesis or the base table). The result is an antichain: a*t does
not divide u since a does not divide u; and if u | a*t for a summand
t of the representation of m, then, u being coprime to a, the
quotient a*t/u is divisible by a, so a*t >= a*u > n-u (using
u > n/(a+1)), contradicting a*t <= a*m = n-u. Existence of u is a
finite gap check: log u must lie in an interval of log-length
log((a+1)(1 - a(theta+1)/n)), while the achievable values
j log b + k log c (k <= K, j fixed mod ord_a(b) by the congruence)
have maximal circular gap G modulo ord_a(b)*log b with
exp(G) < (a+1)(1 - a(theta+1)/N0), and log(N0/(a+1)) exceeds the
largest missing early point of the progressions; `verify.py`
recomputes G and both inequalities for all six triples (with a 1%
margin) and spot-checks the induction step constructively for
N0 < n < N0+400. Hence every n > theta is representable; combined
with the non-representability of the listed bad values (re-proved by
brute force in `verify.py`), theta is exactly the largest
non-representable positive integer. The reviewer (2026-12-27) checked
that this induction gives all six thresholds; the effective base
table and gap check above are ours.

Trust boundary: representability above theta is certified by the
explicit base representations plus the induction/gap argument above
(checked without a solver); non-representability of the listed bad
values is re-proved by independent brute-force search in verify.py,
so no solver trust remains for the final claim. CP-SAT/MILP were used
only to find representations and to scan.

## Verification

verify.py (standard library only) checks: every base representation
for theta < n <= N0 and every stored interval representation (sum,
distinct monomials, antichain); that theta = max(bad) < L; that every
listed bad n is non-representable by an independent DFS over
antichain subsets; the finite gap check giving the induction step for
n > N0, plus a constructive spot-check of that step for
N0 < n < N0+400; and negative controls (comparable summands rejected,
31 non-representable and 32 representable for (2,5,7), and the old
scaling claim failing at n = 2001). It prints PASS.

## Files

- solve.py, solve.log — CP-SAT scan (needs `pip install ortools`)
- verify.py — standard-library verifier (prints PASS)
- results.json — theta, bad list, L, and interval representations
- base_reps.json — explicit representations for theta < n <= N0 (induction base, added 2026-12-27)
- SUBMISSION.md — signed submission statement
- SHA256SUMS — checksums
