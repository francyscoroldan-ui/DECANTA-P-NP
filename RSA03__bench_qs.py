"""Test the existing SIQS category method on independent synthetic moduli.
Limits deliberately confined to small mathematical benchmark instances."""
from bench_rsa import *
import subprocess,sys
def main_qs():
 out=[]
 for bits,b,m in [(80,1200,10000),(96,2500,18000),(112,5000,30000),(128,10000,50000),(144,18000,80000)]:
  for i in range(5):
   n,p,q,seed,gu=gen(bits,0);t=time.perf_counter_ns()
   r=dict(bits=bits,id=i,n=str(n),seed=seed,p=str(p),q=str(q),prime_bound=b,interval=m,budget_s=3)
   try:
    z=subprocess.run([sys.executable,str(P/'qs_worker.py'),str(n),str(b),str(m)],capture_output=True,text=True,timeout=3,check=True)
    factors=sorted(json.loads(z.stdout));ok=factors==[p,q];r.update(status='solved' if ok else 'no_factor',factors=[str(k) for k in factors])
   except subprocess.TimeoutExpired:r['status']='budget'
   except subprocess.CalledProcessError as e:r.update(status='error',detail=e.stderr[-500:])
   r['wall_us']=(time.perf_counter_ns()-t)/1000;v,vp=val(n,p,q);r.update(verify_us=v,verify_probable_primes_us=vp)
   out.append(r);(P/'resultados_qs.json').write_text(json.dumps(out,indent=2))
  print(bits,sum(z['status']=='solved' for z in out if z['bits']==bits),'/5',flush=True)
if __name__=='__main__':main_qs()
