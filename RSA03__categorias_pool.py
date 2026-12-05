"""Known synthetic prime domain; compare two exact group representations."""
from bench_rsa import *
import bisect,sys
from math import gcd,isqrt,comb
def size(x,seen=None):
 seen=set() if seen is None else seen
 if id(x) in seen:return 0
 seen.add(id(x));s=sys.getsizeof(x)
 if isinstance(x,(tuple,list)):s+=sum(size(y,seen) for y in x)
 return s
class Tree:
 def __init__(self,p):
  self.p=sorted(p);self.k=len(p);self.a=[0]*(2*self.k);self.a[self.k:]=self.p
  for i in range(self.k-1,0,-1):self.a[i]=self.a[i*2]*self.a[i*2+1]
 def binary(self,n,open_domain=False):
  i=1;tests=0;maxbits=0;work=0
  if open_domain:
   g=gcd(n,self.a[1]);tests+=1;work+=self.a[1].bit_length();maxbits=self.a[1].bit_length()
   if g==1:return None,tests,work,maxbits
   if g!=n:return g,tests,work,maxbits
  while i<self.k:
   i*=2;z=self.a[i];g=gcd(n,z);tests+=1;work+=z.bit_length();maxbits=max(maxbits,z.bit_length())
   if 1<g<n:return g,tests,work,maxbits
   if g==1:i+=1
  return None,tests,work,maxbits
 def interval(self,n):
  # Correct when both factors are in the known domain.
  lo=bisect.bisect_left(self.p,(n+self.p[-1]-1)//self.p[-1])+self.k
  hi=bisect.bisect_right(self.p,isqrt(n))+self.k
  nodes=[];width=max(0,hi-lo)
  while lo<hi:
   if lo&1:nodes.append(lo);lo+=1
   if hi&1:hi-=1;nodes.append(hi)
   lo//=2;hi//=2
  nodes.sort() # largest group first
  work=tests=maxbits=0
  for i in nodes:
   z=self.a[i];g=gcd(n,z);tests+=1;work+=z.bit_length();maxbits=max(maxbits,z.bit_length())
   if 1<g<n:return g,tests,work,maxbits,width
  return None,tests,work,maxbits,width
def bench(fn,queries,reps=5):
 times=[]
 for _ in range(3):
  t=time.perf_counter_ns()
  for _ in range(reps):
   for n,p,q in queries:assert fn(n,p,q)
  times.append((time.perf_counter_ns()-t)/1000/reps/len(queries))
 return S.median(times)
def main():
 rows=[]
 for bits in (64,128,256,512,1024,2048,3072,4096):
  k=128 if bits<=512 else 64
  p=set()
  t=time.perf_counter_ns()
  while len(p)<k:
   n,a,b,_,_=gen(bits,0)
   p.add(a)
   if len(p)<k:p.add(b)
  gen_us=(time.perf_counter_ns()-t)/1000;ps=sorted(p);t=time.perf_counter_ns();tree=Tree(ps);prep=(time.perf_counter_ns()-t)/1000
  qs=[]
  while len(qs)<200:
   a,b=sorted(R.sample(ps,2));n=a*b
   if n.bit_length()==bits:qs.append((n,a,b))
  bstats=[tree.binary(n) for n,a,b in qs];istats=[tree.interval(n) for n,a,b in qs]
  assert all(x[0] in (q[1],q[2]) for x,q in zip(bstats,qs)) and all(x[0] in (q[1],q[2]) for x,q in zip(istats,qs))
  vt=bench(lambda n,a,b:a*b==n,qs,20)
  bt=bench(lambda n,a,b:tree.binary(n)[0] in (a,b),qs,4)
  it=bench(lambda n,a,b:tree.interval(n)[0] in (a,b),qs,4)
  ot=bench(lambda n,a,b:tree.binary(n,True)[0] in (a,b),qs,4)
  # Compare product-tree miss, including one known factor, not as proof of no factors.
  miss=mixed=0
  for _ in range(4):
   n,a,b,_,_=gen(bits,0)
   if a not in p and b not in p:
    assert tree.binary(n,True)[0] is None;miss+=1
    c=R.choice(ps);assert tree.binary(c*a,True)[0]==c;mixed+=1
  r=dict(bits=bits,pool_size=k,possible_pairs=comb(k,2),queries=len(qs),generation_us=gen_us,prepare_us=prep,tree_bytes=size((tree.a,tree.p)),verify_us=vt,binary_us=bt,interval_us=it,open_us=ot,ratio_binary=bt/vt,ratio_interval=it/vt,mean_binary_checks=S.mean(x[1] for x in bstats),mean_interval_checks=S.mean(x[1] for x in istats),mean_binary_operand_bits=S.mean(x[2] for x in bstats),mean_interval_operand_bits=S.mean(x[2] for x in istats),mean_candidates=S.mean(x[4] for x in istats),outside_misses=miss,one_factor_solved=mixed)
  rows.append(r);(P/'resultados_pool.json').write_text(json.dumps(rows,indent=2));print(bits,k,round(bt,3),round(it,3),round(vt,3),round(r['mean_candidates'],1),flush=True)
if __name__=='__main__':main()
