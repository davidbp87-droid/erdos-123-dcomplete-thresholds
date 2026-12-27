#!/usr/bin/env python3
"""Stdlib verifier for #123 results.json + base_reps.json (no solver).

Correction 2026-12-27 (EPAD review 3u1hwx): the previous scaling step
was wrong -- n = a^t*m with m in [L,aL) need not hold, since a^t must
divide n. It is replaced by the reviewer's induction, made effective
here: explicit antichain representations for every theta < n <= N0
(base_reps.json, checked literally below), and for n > N0 either
multiply a representation of n/a by a (a | n), or add one monomial
u = b^j c^k > n/(a+1) with u = n (mod a) to a times a representation
of (n-u)/a. Existence of u for n > N0 is the finite gap check below.
Non-representability of the listed bad values is re-proved by brute
force. See README.md for the full proof.
"""
import json, math, sys
sys.setrecursionlimit(10000)

# (K, N0) per triple: u = b^j c^k with k <= K suffices for n > N0.
PARAMS = {(2,5,7):(2,2000),(2,5,11):(1,2000),(3,5,7):(4,1998),
          (3,5,11):(3,3007),(2,7,11):(3,2000),(3,7,11):(3,11716)}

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

def gap_check(a,b,c,theta,K,N0):
    """Verify u exists for every n > N0 with a not dividing n.

    log u must lie in (log(n/(a+1)), log(n-a(theta+1))], an interval of
    log-length log((a+1)(1-a(theta+1)/n)) > log R for n > N0, where
    R = exp(G), G = max circular gap below. Achievable log u are
    j*log b + k*log c (k<=K, j = j0(k,r) mod t, t = ord_a(b),
    b^j c^k = r = n mod a); modulo t*log b these are the offsets
    computed here, whose maximal circular gap is G. A periodic point
    in the interval exceeding B1 = max_k(j0 log b + k log c - t log b)
    is genuinely achievable (missing early points of each progression
    are <= B1). We check log(N0/(a+1)) > B1 and the ratio bound at N0
    (both monotone in n), with a 1% margin absorbing float error
    (gaps are O(1), float error ~1e-12).
    """
    alpha,beta=math.log(b),math.log(c); t=1
    while pow(b,t,a)!=1: t+=1
    G=0.0; B1=-1e18
    for r in range(1,a):
        offs=[]
        for k in range(K+1):
            js=[j for j in range(t) if pow(b,j,a)*pow(c,k,a)%a==r]
            if js:
                offs.append((js[0]*alpha+k*beta)%(t*alpha))
                B1=max(B1,js[0]*alpha+k*beta-t*alpha)
        assert offs,(a,b,c,r)
        offs=sorted(set(round(x,12) for x in offs))
        gaps=[offs[i+1]-offs[i] for i in range(len(offs)-1)]
        gaps.append(offs[0]+t*alpha-offs[-1])
        G=max(G,max(gaps))
    R=math.exp(G)
    assert math.log(N0/(a+1)) > B1+0.01,(a,b,c,'B1',B1)
    assert (a+1)*(1-a*(theta+1)/N0) > R*1.01,(a,b,c,'ratio',R)
    return G,R,B1

def main():
    res=json.load(open('results.json'))
    base=json.load(open('base_reps.json'))
    ok=True
    for key,e in sorted(res.items()):
        a,b,c=map(int,key.split(','))
        L,theta,bad=e['L'],e['theta'],e['bad']
        K,N0=PARAMS[(a,b,c)]
        reps={int(n):t for n,t in base[key].items()}
        assert set(range(theta+1,N0+1))<=set(reps),(key,'base coverage')
        good=all(check_rep(n,t,a,b,c) for n,t in reps.items())
        interval_ok=all(check_rep(int(n),t,a,b,c)
                        for n,t in e['interval_reps'].items())
        assert theta==max(bad) and theta<L
        bad_ok=all(not representable_bruteforce(a,b,c,n) for n in bad)
        G,R,B1=gap_check(a,b,c,theta,K,N0)
        # spot-check the induction step constructively just above N0:
        # find u and verify the assembled representation literally,
        # using base reps for (n-u)/a when it is <= N0.
        step_ok=True
        for n in range(N0+1,N0+400):
            if n%a==0:
                m=n//a
                if m in reps:
                    step_ok&=check_rep(n,[a*t for t in reps[m]],a,b,c)
                continue
            found=False
            u=1
            cand=[]
            x=1
            while x<n:
                y=x
                while y<n:
                    if y>n/(a+1) and y%a==n%a and y<=n-a*(theta+1):
                        cand.append(y)
                    if y>n//c: break
                    y*=c
                if x>n//b: break
                x*=b
            for u in cand:
                m=(n-u)//a
                if m in reps and check_rep(n,[u]+[a*t for t in reps[m]],a,b,c):
                    found=True; break
            step_ok&=found
        print(key,'theta',theta,'N0',N0,'K',K,'Rgap',round(R,4),
              'base-reps-ok',good,'interval-ok',interval_ok,
              'bad-nonrep-ok',bad_ok,'step-spot-ok',step_ok)
        ok&=good and interval_ok and bad_ok and step_ok
    # negative controls
    assert not check_rep(31,[16,10,5],2,5,7)     # 10 divisible by 5
    assert not check_rep(30,[25,5],2,5,7)        # antichain fails
    assert check_rep(32,[32],2,5,7)
    assert not representable_bruteforce(2,5,7,31)
    assert representable_bruteforce(2,5,7,32)
    # the old scaling claim is false: 2001 is not 2^t*m with m in [1000,2000)
    assert all(2001%(2**t)!=0 or not (1000<=2001//(2**t)<2000)
               for t in range(1,12))
    print('negative controls ok')
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)

if __name__=='__main__': main()
