"""Controlled educational RSA/factoring experiment, synthetic keys only.
No network, no external keys, no secret information in the solver.
All times are measured in microseconds on this execution host.
"""
import math,random,time,statistics,json,sys,os
from pathlib import Path
from sympy import nextprime,isprime
from itertools import combinations
ROOT=Path(__file__).parent
SEED=20261204;R=random.Random(SEED);BUDGET=.60
E=65537
def prime(bits):
    while True:
        p=int(nextprime(R.randrange(1<<(bits-1),1<<bits)|1))
        if p.bit_length()==bits and math.gcd(E,p-1)==1:return p
def balanced(bits,close=False):
    k=bits//2
    while True:
        p=prime(k)
        if close:
            q=int(nextprime(p+R.randrange(2,1<<max(2,k//4))))
            if q.bit_length()!=k or math.gcd(E,q-1)!=1:continue
        else:q=prime(k)
        if p==q:continue
        n=p*q
        if n.bit_length()==bits:return n,min(p,q),max(p,q)

def fermat(n,steps,deadline):
    a=math.isqrt(n)
    if a*a<n:a+=1
    diff=a*a-n
    for k in range(1,steps+1):
        if k%256==0 and time.perf_counter()>=deadline:return None,k
        b=math.isqrt(diff)
        if b*b==diff and a-b>1:return (a-b,a+b),k
        diff+=2*a+1;a+=1
    return None,steps

def brent(n,deadline):
    if n%2==0:return 2,1
    rng=random.Random(n^0xDECADA);steps=0
    while time.perf_counter()<deadline:
        y=rng.randrange(1,n);c=rng.randrange(1,n);m=128;g=r=1
        def f(x):return (x*x+c)%n
        while g==1:
            x=y
            for _ in range(r):
                y=f(y);steps+=1
                if steps%256==0 and time.perf_counter()>=deadline:return None,steps
            k=0
            while k<r and g==1:
                ys=y;prod=1
                for _ in range(min(m,r-k)):
                    y=f(y);prod=prod*abs(x-y)%n;steps+=1
                    if steps%256==0 and time.perf_counter()>=deadline:return None,steps
                g=math.gcd(prod,n);k+=m
            r*=2
        if g==n:
            g=1
            while g==1:
                ys=f(ys);steps+=1;g=math.gcd(abs(x-ys),n)
                if steps%256==0 and time.perf_counter()>=deadline:return None,steps
        if 1<g<n:return g,steps
    return None,steps

# Same algorithm for all unknown inputs. Explicit small fixed budget before rho.
def decanta(n,seconds=BUDGET):
    t=time.perf_counter_ns();cpu=time.process_time_ns()
    deadline=time.perf_counter()+seconds
    factors,checks=fermat(n,256,deadline)
    route='difference of squares';steps=0
    if factors is None:
        route='Brent rho';p,steps=brent(n,deadline)
        if p is not None:factors=(p,n//p)
    return dict(status='solved' if factors else 'budget',factors=sorted(factors) if factors else None,route=route,fermat_checks=checks,rho_steps=steps,solve_us=(time.perf_counter_ns()-t)/1000,cpu_us=(time.process_time_ns()-cpu)/1000)

def trial(n,seconds=.15):
    t=time.perf_counter_ns();deadline=time.perf_counter()+seconds
    i=3;steps=0
    if n%2==0:return dict(status='solved',us=(time.perf_counter_ns()-t)/1000,checks=1)
    while i*i<=n:
        steps+=1
        if n%i==0:return dict(status='solved',us=(time.perf_counter_ns()-t)/1000,checks=steps)
        i+=2
        if steps%256==0 and time.perf_counter()>=deadline:break
    return dict(status='budget',us=(time.perf_counter_ns()-t)/1000,checks=steps)

def verify_product(n,p,q):return p>1 and q>1 and p*q==n
def verify_full(n,p,q):return verify_product(n,p,q) and bool(isprime(p)) and bool(isprime(q))
def measure(fn,reps):
    ts=[];cp=[]
    for _ in range(3):
        t=time.perf_counter_ns();c=time.process_time_ns()
        for j in range(reps):z=fn()
        cp.append((time.process_time_ns()-c)/reps/1000);ts.append((time.perf_counter_ns()-t)/reps/1000)
        assert z
    return statistics.median(ts),statistics.median(cp)
def rsa_roundtrip(n,p,q):
    # Educational textbook RSA; intentionally no padding, never for real use.
    lam=math.lcm(p-1,q-1);d=pow(E,-1,lam)
    m=R.randrange(2,n-1);ct=pow(m,E,n);pt=pow(ct,d,n)
    assert pt==m and pow(pt,E,n)==ct
    pub,pc=measure(lambda:pow(m,E,n)==ct,300)
    pri,dc=measure(lambda:pow(ct,d,n)==m,100)
    return dict(message=m,ciphertext=ct,decryption_verified=True,public_us=pub,private_us=pri)

def run_unknown():
    rows=[]
    # 5 independent pairs per condition per size. No actual RSA service.
    for bits in (24,32,40,48,56,64,72,80,96,112,128):
        for kind in ('independent','close'):
            for j in range(5):
                n,p,q=balanced(bits,kind=='close')
                # Independently generated ground truth is never passed to decanta.
                x=decanta(n)
                if x['status']=='solved':
                    assert x['factors']==[p,q] and verify_full(n,*x['factors'])
                vu,vc=measure(lambda:verify_product(n,p,q),10000)
                vf,fc=measure(lambda:verify_full(n,p,q),200)
                r=dict(bits=bits,kind=kind,rep=j,n=str(n),p=str(p),q=str(q),gap=str(q-p),verify_product_us=vu,verify_product_cpu_us=vc,verify_full_us=vf,verify_full_cpu_us=fc,**x)
                if x['status']=='solved':
                    r.update(ratio_product=x['solve_us']/vu,ratio_full=x['solve_us']/vf)
                    r['rsa']=rsa_roundtrip(n,p,q)
                if bits<=48 and kind=='independent':r['trial_baseline']=trial(n)
                rows.append(r)
            sample=rows[-5:];yes=[z for z in sample if z['status']=='solved']
            print(bits,kind,len(yes),'/5', 'median solve us',round(statistics.median(z['solve_us'] for z in yes),2) if yes else None,'product us',round(statistics.median(z['verify_product_us'] for z in sample),3),flush=True)
            json.dump(rows,open(ROOT/'resultados_factorizacion.json','w'),indent=2,default=str)
    return rows

def run_catalog():
    # Precompute a deliberately restricted, synthetic generating domain, not
    # all primes of this size. Distinct future pairs are chosen AFTER building.
    pool=sorted({prime(20) for _ in range(600)})[:512];assert len(pool)==512
    t0=time.perf_counter_ns();c0=time.process_time_ns()
    index={p*q:(p,q) for p,q in combinations(pool,2)}
    prep=(time.perf_counter_ns()-t0)/1000;cpu=(time.process_time_ns()-c0)/1000
    assert len(index)==512*511//2
    # Approximate CPython structure and keys/values; referenced primes shared.
    mem=sys.getsizeof(index)+sum(sys.getsizeof(k)+sys.getsizeof(v) for k,v in index.items())+sys.getsizeof(pool)+sum(sys.getsizeof(p) for p in pool)
    chosen=R.sample(list(combinations(pool,2)),2000)
    queries=[(p*q,p,q) for p,q in chosen]
    def bench(fn):
        t=time.perf_counter_ns();c=time.process_time_ns()
        for _ in range(20):
            for n,p,q in queries:assert fn(n,p,q)
        return (time.perf_counter_ns()-t)/len(queries)/20/1000,(time.process_time_ns()-c)/len(queries)/20/1000
    # Retrieval returns both factors and equality is checked in measurement.
    look,lc=bench(lambda n,p,q:index.get(n)==(p,q))
    ver,vc=bench(verify_product)
    # Misses must never be interpreted as impossible: valid out-of-domain keys.
    outside=[]
    for _ in range(50):
        n,p,q=balanced(40)
        while p in pool or q in pool:n,p,q=balanced(40)
        assert n not in index
        sol=decanta(n)
        if sol['status']=='solved':assert sol['factors']==[p,q]
        outside.append(sol)
    result=dict(primes=len(pool),entries=len(index),prepare_us=prep,prepare_cpu_us=cpu,approx_bytes=mem,queries=len(queries),lookup_us=look,lookup_cpu_us=lc,verify_us=ver,verify_cpu_us=vc,ratio=look/ver,outside_misses=len(outside),outside_solved=sum(x['status']=='solved' for x in outside),outside_median_us=statistics.median(x['solve_us'] for x in outside))
    print('catalog',result,flush=True);json.dump(result,open(ROOT/'resultados_catalogo.json','w'),indent=2)
    return result
if __name__=='__main__':
    run_unknown();run_catalog()
