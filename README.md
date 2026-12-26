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

For each triple, CP-SAT (OR-Tools) decides representability of every
n = 1..LIM (LIM = 2000, and 4000 for (3,7,11)): binary variables for
monomials <= n, sum = n, and x_u + x_v <= 1 for every comparable pair
u | v. Explicit representations are stored for all n in [L, aL)
(L = LIM/a). Scaling finishes the proof: any n >= L writes as
n = a^t * m with m in [L, aL), and multiplying a representation of m
by a^t gives distinct monomials a^(i+t) b^j c^k, still an antichain,
summing to n. Hence every n >= L is representable; combined with the
scan below LIM and theta < L, theta is exactly the largest
non-representable positive integer.

Trust boundary: representability above theta is certified by explicit
representations (checked without a solver); non-representability of
the listed bad values is re-proved by independent brute-force search
in verify.py, so no solver trust remains for the final claim. CP-SAT
was used only to find representations and to scan.

## Verification

verify.py (standard library only) checks: every stored interval
representation (sum, distinct monomials, antichain); that the
interval is exactly [L, aL); that theta = max(bad) < L; that every
listed bad n is non-representable by an independent DFS over
antichain subsets; spot representability just above theta by the same
DFS; and negative controls (comparable summands rejected, 31
non-representable and 32 representable for (2,5,7)). It prints PASS.

## Files

- solve.py, solve.log — CP-SAT scan (needs `pip install ortools`)
- verify.py — standard-library verifier (prints PASS)
- results.json — theta, bad list, L, and interval representations
- SUBMISSION.md — signed submission statement
- SHA256SUMS — checksums
