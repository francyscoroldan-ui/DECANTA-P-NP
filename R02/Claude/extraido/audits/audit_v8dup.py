#!/usr/bin/env python3
"""Differential regression: original V8 vs patched V8 vs brute oracle,
on random tables with DUPLICATE rows (the bug trigger) over q in {2,3,4}."""
import sys, importlib, itertools, random

def load(pathdir):
    sys.path.insert(0, pathdir)
    for m in ("hibrido","residual"):
        sys.modules.pop(m, None)
    mod = importlib.import_module("hibrido")
    sys.path.pop(0)
    return mod

def brute(n,q,tabs):
    cnt=0; wit=None
    for a in itertools.product(range(q),repeat=n):
        if all(tuple(a[v] for v in vs) in {tuple(r) for r in rows} for vs,rows in tabs):
            cnt+=1; wit=a if wit is None else wit
    return cnt, wit

def gen(rng):
    q=rng.choice([2,3,4]); n=rng.randint(1,4); m=rng.randint(1,4); tabs=[]
    for _ in range(m):
        r=rng.randint(1,min(2,n)); scope=tuple(rng.sample(range(n),r))
        allrows=list(itertools.product(range(q),repeat=r))
        k=rng.randint(1,len(allrows)); base=rng.sample(allrows,k)
        # inject duplicates
        rows=base+[rng.choice(base) for _ in range(rng.randint(0,3))]
        rng.shuffle(rows)
        tabs.append((scope,tuple(rows)))
    return n,q,tuple(tabs)

if __name__=="__main__":
    ORIG="/tmp/claude-0/s/816721159810/scratchpad/code/v8/decanta_v8"
    PATCH="/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted/v8_patch/decanta_v8"
    rng=random.Random(8812026)
    orig_wrong=0; orig_crash=0; patch_wrong=0; patch_crash=0; N=1500
    examples=[]
    for _ in range(N):
        n,q,tabs=gen(rng)
        tcnt,_=brute(n,q,tabs)
        # original (fresh import each time to avoid lru_cache cross-talk on identical scopes)
        mo=load(ORIG)
        try:
            (oc,ow),_=mo.solve(n,q,[(tuple(vs),tuple(tuple(r) for r in rows)) for vs,rows in tabs])
            if oc!=tcnt: orig_wrong+=1; examples.append(("WRONG-ORIG",n,q,tabs,oc,tcnt))
        except AssertionError:
            orig_crash+=1
            if len(examples)<12: examples.append(("CRASH-ORIG",n,q,tabs,"assert",tcnt))
        except Exception as ex:
            orig_crash+=1
        mp=load(PATCH)
        try:
            (pc,pw),_=mp.solve(n,q,[(tuple(vs),tuple(tuple(r) for r in rows)) for vs,rows in tabs])
            if pc!=tcnt: patch_wrong+=1; examples.append(("WRONG-PATCH",n,q,tabs,pc,tcnt))
        except AssertionError:
            patch_crash+=1; examples.append(("CRASH-PATCH",n,q,tabs,"assert",tcnt))
        except Exception as ex:
            patch_wrong+=1; examples.append(("EXC-PATCH",n,q,tabs,repr(ex),tcnt))
    print(f"N={N} duplicate-row instances, q in 2,3,4")
    print(f"  ORIGINAL V8 : wrong_count={orig_wrong}  crash(assert/other)={orig_crash}")
    print(f"  PATCHED  V8 : wrong_count={patch_wrong}  crash={patch_crash}")
    for e in examples[:6]: print("   ex:",e[:5])
    assert patch_wrong==0 and patch_crash==0, "PATCH FAILED on some instance"
    print("-> patched V8 matches brute #SAT on all; original is unreliable on duplicates.")
