"""Generate disposable RSA keys through a cryptographic library in the lab."""
from bench_prepared import fac2,PRE,D,C,P
from bench_rsa import val
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives import hashes
import json,time
def main():
 m=(D*2)();PRE(m);rows=[]
 for bits in (2048,3072,4096):
  for i in range(6):
   t=time.perf_counter_ns();key=rsa.generate_private_key(public_exponent=65537,key_size=bits);g=(time.perf_counter_ns()-t)/1000
   k=key.private_numbers();n,p,q=k.public_numbers.n,k.p,k.q
   assert n.bit_length()==bits and p*q==n
   # Control: real RSA-OAEP roundtrip with the disposable key. No live systems.
   pad=padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),algorithm=hashes.SHA256(),label=None)
   m0=b'Decanta synthetic key control';ct=key.public_key().encrypt(m0,pad);assert key.decrypt(ct,pad)==m0
   r=fac2(n,1,65536,1000)
   if r['solved']:assert r['factor'] in (p,q)
   v,vp=val(n,p,q)
   rows.append(dict(bits=bits,id=i,n=str(n),p=str(p),q=str(q),generator='cryptography/OpenSSL',generation_us=g,oaep_control=True,budget_ms=1000,solver=r,verify_product_us=v,verify_probable_primes_us=vp))
   (P/'resultados_rsa_control.json').write_text(json.dumps(rows,indent=2))
  print(bits,sum(x['solver']['solved'] for x in rows if x['bits']==bits),'/6',flush=True)
if __name__=='__main__':main()
