from bench_rsa import gen,val,P,R
import subprocess,sys,json,time,statistics
def main():
 a=json.load(open(P/'resultados_qs.json'));out=[]
 # Exactly the failed moduli from 128 and 144, plus 160-bit new samples.
 cases=[(x['bits'],x['id'],int(x['n']),int(x['p']),int(x['q'])) for x in a if x['bits'] in (128,144) and x['id']<3]
 for i in range(2):
  n,p,q,seed,_=gen(160,0);cases.append((160,i,n,p,q))
 for bits,i,n,p,q in cases:
  b,m={128:(7000,40000),144:(14000,60000),160:(22000,90000)}[bits]
  t=time.perf_counter_ns();r=dict(bits=bits,id=i,n=str(n),p=str(p),q=str(q),prime_bound=b,interval=m,budget_s=10)
  try:
   z=subprocess.run([sys.executable,str(P/'qs_worker.py'),str(n),str(b),str(m)],capture_output=True,text=True,timeout=10,check=True);f=sorted(json.loads(z.stdout));r['status']='solved' if f==[p,q] else 'no_factor'
   r['factors']=[str(x) for x in f]
  except subprocess.TimeoutExpired:r['status']='budget'
  except subprocess.CalledProcessError as e:r.update(status='error',detail=e.stderr[-300:])
  r['wall_us']=(time.perf_counter_ns()-t)/1000;r['verify_product_us'],r['verify_probable_primes_us']=val(n,p,q)
  out.append(r);(P/'resultados_qs_ext.json').write_text(json.dumps(out,indent=2));print(bits,i,r['status'],round(r['wall_us']/1e6,3),flush=True)
if __name__=='__main__':main()
