#!/usr/bin/env python3
"""Exact d-completeness thresholds theta(a,b,c) (Erdos #123).
theta = largest positive integer NOT a sum of distinct monomials
a^i b^j c^k forming a divisibility antichain.
Method: CP-SAT representation search for n=1..LIM; explicit
representations on [L, aL) plus scaling by a give all n>=L.
Requires ortools (pip install ortools)."""
import itertools, json, time, sys
try:
    from ortools.sat.python import cp_model
except ImportError:
    sys.path.insert(0, '../.i1scratch/pylibs')
    from ortools.sat.python import cp_model

TRIPLES = [(2,5,7),(2,5,11),(3,5,7),(3,5,11),(2,7,11),(3,7,11)]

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

def rep(M,n):
    cand=[m for m in M if m<=n]
    model=cp_model.CpModel()
    xs=[model.NewBoolVar(f'x{i}') for i in range(len(cand))]
    model.Add(sum(m*x for m,x in zip(cand,xs))==n)
    for i,j in itertools.combinations(range(len(cand)),2):
        if cand[j]%cand[i]==0: model.Add(xs[i]+xs[j]<=1)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=60
    s.parameters.num_search_workers=2
    st=s.Solve(model)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        return [cand[i] for i in range(len(cand)) if s.Value(xs[i])]
    assert st==cp_model.INFEASIBLE, (n,st)
    return None

def main():
    out={}
    for (a,b,c) in TRIPLES:
        LIM = 4000 if (a,b,c)==(3,7,11) else 2000
        L = LIM//a
        M=mons(a,b,c,LIM); bad=[]; reps={}; t=time.time()
        for n in range(1,LIM+1):
            r=rep(M,n)
            if r is None: bad.append(n)
            elif n>=L: reps[n]=r
        theta=max(bad) if bad else 0
        assert theta < L, ((a,b,c),theta,L)
        out[f'{a},{b},{c}']={'theta':theta,'bad':bad,'L':L,'LIM':LIM,
                             'interval_reps':{str(k):v for k,v in reps.items()}}
        print((a,b,c),'theta',theta,'bad count',len(bad),'L',L,
              't',round(time.time()-t,1),flush=True)
    with open('results.json','w') as f: json.dump(out,f)
    print('DONE')

if __name__=='__main__': main()
