#!/usr/bin/env python3
"""Independent audit of §5 occ.py signed OCT (signed_cut) via iterative compression.
Brute oracle: min signed-vertex-deletion to make the signed graph balanced
(s=1 edge => endpoints differ; s=0 edge => endpoints equal), by union-find+parity."""
import sys, random, itertools
sys.path.insert(0, "/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted")
import occ

def balanced(n, edges, deleted):
    par=list(range(n)); wt=[0]*n
    def find(a):
        root=a; p=0
        while par[root]!=root: p^=wt[root]; root=par[root]
        return root,p
    def union(a,b,c):
        ra,pa=find(a); rb,pb=find(b)
        if ra==rb: return (pa^pb)==c
        par[ra]=rb; wt[ra]=pa^pb^c; return True
    for u,v,s in edges:
        if u in deleted or v in deleted: continue
        need = 1 if s==1 else 0
        if not union(u,v,need): return False
    return True

def brute_min_oct(n, edges, kmax):
    verts=list(range(n))
    for size in range(0, kmax+1):
        for B in itertools.combinations(verts, size):
            if balanced(n, edges, set(B)): return size
    return None  # > kmax

if __name__ == "__main__":
    rng=random.Random(5151)
    tot=0; ok=0; bugs=[]; existed=0; none_cases=0
    for _ in range(2500):
        n=rng.randint(1,7); k=rng.randint(0,3)
        E=rng.randint(0, n*(n-1)//2 + 2)
        edges=[]
        for _ in range(E):
            u=rng.randrange(n); v=rng.randrange(n)
            if u==v: continue
            edges.append((u,v,rng.randint(0,1)))
        edges=tuple(edges)
        bmin=brute_min_oct(n, edges, k)
        try:
            B,stats=occ.signed_cut(n, [list(e) for e in edges], k)
        except Exception as ex:
            bugs.append(('EXC',n,edges,repr(ex))); continue
        tot+=1
        if bmin is not None:   # a <=k solution exists
            existed+=1
            good = (B is not None) and (len(B)<=k) and balanced(n, edges, set(B))
        else:                  # no <=k solution
            none_cases+=1
            good = (B is None)
        if good: ok+=1
        else: bugs.append((n,edges,k,'brute_min=',bmin,'got_B=',B))
    print(f"occ signed_cut audit: trials={tot} passed={ok} bugs={len(bugs)}")
    print(f"  (<=k solution existed in {existed} cases; correctly-None expected in {none_cases})")
    for b in bugs[:8]: print("   BUG:", b)
    assert not bugs, "occ.py discrepancy"
    print("-> signed OCT iterative compression is complete+sound vs brute on all trials.")
