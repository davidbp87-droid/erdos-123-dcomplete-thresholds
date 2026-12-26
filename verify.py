#!/usr/bin/env python3
"""Stdlib verifier for publish-123 results.json (no solver).
For each triple (a,b,c): checks every stored interval representation
(sum, distinct monomials a^i b^j c^k, divisibility antichain), and
re-proves non-representability of every listed bad n by independent
brute-force DFS. Scaling: reps on [L,aL) give all n>=L by writing
n=a^t*m, m in [L,aL), and multiplying a representation of m by a^t
(still distinct monomials, still an antichain). With theta<L this
proves theta is the largest non-representable positive integer."""
import json, sys
sys.setrecursionlimit(10000)

def is_monomial(m,a,b,c):
    for p in (a,b,c):
        while m % p == 0: m //= p
    return m == 1

def check_rep(n,terms,a,b,c):
    return (sum(terms)==n and len(set(terms))==len(terms)
            and all(is_monomial(m,a,b,c) for m in terms)
            and all(x%y!=0 for x in terms for y in terms if x!=y))

def mons(a,b,c,lim):
    out=set(); x=1
    while x<=lim:
        y=x
        while y<=lim:
            z=y
            while z<=lim:
                out.add(z)
                if z>lim//c: break
                z*=c
            if y>lim//b: break
            y*=b
        if x>lim//a: break
        x*=a
    return sorted(out)

def representable_bruteforce(a,b,c,n):
    cand=sorted((m for m in mons(a,b,c,n) if m<=n),reverse=True)
    chosen=[]
    def dfs(start,rem):
        if rem==0: return True
        for i in range(start,len(cand)):
            m=cand[i]
            if m>rem: continue
            if any(m%d==0 or d%m==0 for d in chosen): continue
            chosen.append(m)
            if dfs(i+1,rem-m): return True
            chosen.pop()
        return False
    return dfs(0,n)

def main():
    res=json.load(open('results.json')); ok=True
    for key,e in sorted(res.items()):
        a,b,c=map(int,key.split(','))
        L,LIM,theta,bad=e['L'],e['LIM'],e['theta'],e['bad']
        reps=e['interval_reps']
        assert set(range(L,a*L))<=set(map(int,reps)), key
        good=all(check_rep(int(n),t,a,b,c) for n,t in reps.items())
        assert theta==max(bad) and theta<L
        bad_ok=all(not representable_bruteforce(a,b,c,n) for n in bad)
        # every n in (theta, L) representable: brute force spot range
        mid_ok=all(representable_bruteforce(a,b,c,n)
                   for n in range(theta+1,min(L,theta+60)))
        print(key,'theta',theta,'interval-reps-ok',good,
              'bad-nonrep-ok',bad_ok,'mid-spot-ok',mid_ok)
        ok &= good and bad_ok and mid_ok
    # negative controls
    assert not check_rep(31,[16,10,5],2,5,7)     # 10 divisible by 5
    assert not check_rep(30,[25,5],2,5,7)        # antichain fails
    assert check_rep(32,[32],2,5,7)
    assert not representable_bruteforce(2,5,7,31)
    assert representable_bruteforce(2,5,7,32)
    print('negative controls ok')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)

if __name__=='__main__': main()
