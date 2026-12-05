"""Reusable exact categories for XOR of independent AND gates.
Balanced product tree of two-entry counting vectors. No known solution cached.
"""
from time import perf_counter_ns
from random import Random
from statistics import median
from pathlib import Path
import json

def convolution(a,b):return a[0]*b[0]+a[1]*b[1],a[0]*b[1]+a[1]*b[0]
def leaf(pins):
    free=sum(x is None for x in pins)
    return (1<<free,0) if 0 in pins else ((1<<free)-1,1)
class Index:
    def __init__(self,k,arity=2):
        self.k=k;self.arity=arity;self.n=k*arity;self.size=1<<(k-1).bit_length()
        self.pins=[[None]*arity for i in range(k)]
        self.tree=[(1,0)]*(2*self.size);self.visits=0
        for i in range(k):self.tree[self.size+i]=leaf(self.pins[i])
        for i in range(self.size-1,0,-1):self.tree[i]=convolution(self.tree[2*i],self.tree[2*i+1])
    def update(self,changes):
        # Each variable pin is None,0,1. Recalculate each affected ancestor once.
        dirty=set();self.visits=0
        for v,x in changes.items():
            i,j=divmod(v,self.arity);self.pins[i][j]=x;dirty.add(i+self.size)
        while dirty:
            parent=set()
            for i in dirty:
                self.visits+=1
                if i>=self.size:self.tree[i]=leaf(self.pins[i-self.size])
                else:self.tree[i]=convolution(self.tree[2*i],self.tree[2*i+1])
                if i>1:parent.add(i//2)
            dirty=parent
    def count(self,b):return self.tree[1][b]
    def witness(self,b):
        if not self.count(b):return None
        out=[0]*self.n;todo=[(1,b)]
        while todo:
            i,z=todo.pop()
            if i>=self.size:
                j=i-self.size
                if j>=self.k:assert not z;continue
                pins=self.pins[j];offset=j*self.arity
                for h,x in enumerate(pins):out[offset+h]=(1 if z else 0) if x is None else x
                assert int(all(out[offset:offset+self.arity]))==z
            else:
                a,c=self.tree[2*i],self.tree[2*i+1]
                x=0 if a[0] and c[z] else 1
                assert a[x] and c[x^z]
                todo.append((2*i+1,x^z));todo.append((2*i,x))
        return tuple(out)

def reference(k,arity,pins,b):
    # Independent closed form: total assignments and signed bias factorize.
    total=1;bias=1
    for i in range(k):
        p=[pins.get(i*arity+j) for j in range(arity)]
        free=p.count(None);all_count=1<<free;ones=int(0 not in p)
        total*=all_count;bias*=all_count-2*ones
    return (total+(-1 if b else 1)*bias)//2
def verify(k,arity,pins,b,w):
    return len(w)==k*arity and all(w[v]==x for v,x in pins.items()) and sum(all(w[i:i+arity]) for i in range(0,len(w),arity))%2==b

if __name__=='__main__':
    out=[];R=Random(20261205)
    for k in (64,256,1024,4096,8192):
        a=perf_counter_ns();ind=Index(k);build=(perf_counter_ns()-a)/1000
        queries=[]
        for j in range(30):
            p={i:R.randrange(2) for i in R.sample(range(2*k),min(2*k,3+j%10))};b=R.randrange(2)
            expected=reference(k,2,p,b)
            a=perf_counter_ns();ind.update(p);c=ind.count(b);query=(perf_counter_ns()-a)/1000;visits=ind.visits
            assert expected==c
            a=perf_counter_ns();w=ind.witness(b);extract=(perf_counter_ns()-a)/1000
            assert bool(w)==bool(c)
            if w:
                ts=[]
                for _ in range(5):
                    a=perf_counter_ns();assert verify(k,2,p,b,w);ts.append((perf_counter_ns()-a)/1000)
                v=median(ts)
            else:v=None
            a=perf_counter_ns();ind.update({i:None for i in p});reset=(perf_counter_ns()-a)/1000
            assert ind.count(1)==(4**k-2**k)//2
            queries.append(dict(pins=len(p),update_count_us=query,extract_us=extract,verify_us=v,rollback_us=reset,visits=visits,ratio=None if v is None else (query+extract)/v))
        row=dict(n=2*k,k=k,build_us=build,nodes=2*ind.size-1,queries=queries)
        out.append(row);print(k,round(build/1000,3),round(median(x['update_count_us'] for x in queries)/1000,3),round(median(x['ratio'] for x in queries if x['ratio'] is not None),2),flush=True)
    (Path(__file__).parent/'resultados_indice.json').write_text(json.dumps(out))
