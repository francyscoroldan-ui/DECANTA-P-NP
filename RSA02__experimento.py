"""Synthetic semiprimes only. Compare pair dictionary with known-prime product tree."""
from math import gcd,comb
from itertools import combinations
from random import Random
from statistics import median
from time import perf_counter_ns,process_time_ns
from sys import getsizeof
from pathlib import Path
import json
from sympy import primerange

R=Random(20261205)
def product_tree(ps):
    # layers bottom-up, power-of-two leaves
    layers=[tuple(ps)]
    while len(layers[-1])>1:
        layer=layers[-1]
        layers.append(tuple(layer[i]*layer[i+1] for i in range(0,len(layer),2)))
    return tuple(layers)
def pair(n,g):
    q=n//g
    return (g,q) if g<q else (q,g)
def solve(n,tree,open_domain=True,trace=False):
    # n assumed product of two distinct primes; no known factors supplied.
    depth=len(tree)-1; j=0; checks=0; steps=[]
    if open_domain:
        d=gcd(n,tree[depth][0]);checks+=1
        if d==1:return None,checks,steps
        if d!=n:return pair(n,d),checks,steps
    while depth:
        width=2**(depth-1);d=gcd(n,tree[depth-1][j*2]);checks+=1
        if 1<d<n:
            if trace:steps.append([width*2,width,'split',1])
            return pair(n,d),checks,steps
        if trace:steps.append([width*2,width,'left' if d==n else 'right',comb(width,2)])
        j=j*2+(d==1);depth-=1
    return None,checks,steps
def direct(n,ps):
    for p in ps:
        if n%p==0:return pair(n,p)
    return None
def timing(fn,qs,reps=5):
    w=[];c=[]
    for _ in range(reps):
        t=perf_counter_ns();cpu=process_time_ns()
        for n,p,q in qs:assert fn(n,p,q)
        c.append((process_time_ns()-cpu)/len(qs)/1000)
        w.append((perf_counter_ns()-t)/len(qs)/1000)
    return {'wall_us':median(w),'cpu_us':median(c)}
def build(ps):
    t=perf_counter_ns();tree=product_tree(ps);elapsed=(perf_counter_ns()-t)/1000
    mem=getsizeof(tree)+sum(getsizeof(layer)+sum(getsizeof(p) for p in layer) for layer in tree)
    return tree,elapsed,mem
def run():
    universe=[int(p) for p in primerange(1<<19,1<<20)]
    rs=[]
    for k in (64,512,4096,16384):
        ps=sorted(R.sample(universe,k));pool=set(ps)
        tree,prep,mem=build(ps)
        qs=[]
        for i in range(1000):
            p,q=sorted(R.sample(ps,2));qs.append((p*q,p,q))
        assert all(solve(n,tree,False)[0]==(p,q) for n,p,q in qs)
        assert all(solve(n,tree,True)[0]==(p,q) for n,p,q in qs)
        g=[solve(n,tree,False)[1] for n,p,q in qs]
        off=[p for p in universe if p not in pool]
        outside=[];mixed=[]
        for i in range(100):
            p,q=sorted(R.sample(off,2));assert solve(p*q,tree)[0] is None;outside.append(p*q)
            p,q=sorted([R.choice(ps),R.choice(off)]);assert solve(p*q,tree)[0]==(p,q);mixed.append(p*q)
        row={'primes':k,'possible_pairs':comb(k,2),'root_bits':tree[-1][0].bit_length(),'tree_preparation_us':prep,'tree_mem_bytes':mem,'checks_mean':sum(g)/len(g),'checks_max':max(g),'queries':len(qs),'outside_both_missing':len(outside),'one_known_solved':len(mixed),'direct':timing(lambda n,p,q:direct(n,ps)==(p,q),qs,3),'tree_known_pool':timing(lambda n,p,q:solve(n,tree,False)[0]==(p,q),qs),'tree_open_pool':timing(lambda n,p,q:solve(n,tree,True)[0]==(p,q),qs),'verification':timing(lambda n,p,q:p*q==n,qs)}
        if k<=512:
            t=perf_counter_ns();index={p*q:(p,q) for p,q in combinations(ps,2)};row['dict_preparation_us']=(perf_counter_ns()-t)/1000
            row['dict_mem_bytes']=getsizeof(index)+sum(getsizeof(n)+getsizeof(v) for n,v in index.items())+getsizeof(ps)+sum(getsizeof(p) for p in ps)
            row['pair_dict']=timing(lambda n,p,q:index[n]==(p,q),qs)
            del index
        ex=max(qs,key=lambda x:solve(x[0],tree,False)[1])
        row['example']={'n':ex[0],'factors':list(ex[1:]),'steps':solve(ex[0],tree,False,True)[2]}
        rs.append(row)
        print(json.dumps(row),flush=True)
        Path(__file__).with_name('resultados.json').write_text(json.dumps(rs,indent=2))
if __name__=='__main__':run()
