from bench_rsa import *
from math import comb
L=C.CDLL(str(P/'libpool2.so'));VP=C.c_void_p
MAKE=L.pool_create;MAKE.argtypes=[I,C.POINTER(SBUF),C.POINTER(D)];MAKE.restype=VP
DEL=L.pool_free;DEL.argtypes=[VP];DEL.restype=None
Q=L.pool_query;Q.argtypes=[VP,SBUF,I,I,SBUF,C.POINTER(LL),C.POINTER(D)];Q.restype=I
PAIR=L.pool_pair;PAIR.argtypes=[VP,SBUF,I,SBUF,SBUF,C.POINTER(LL),C.POINTER(D)];PAIR.restype=I
MUL=L.mul_verify;MUL.argtypes=[SBUF,SBUF,SBUF,I,C.POINTER(D)];MUL.restype=I
def test(bits):
 k=128 if bits<=512 else 64;ps=set();t=time.perf_counter_ns()
 while len(ps)<k:
  _,p,q,_,_=gen(bits,0);ps.add(p)
  if len(ps)<k:ps.add(q)
 gu=(time.perf_counter_ns()-t)/1000;ps=sorted(ps)
 a=(SBUF*k)(*[str(x).encode() for x in ps]);meta=(D*4)();idx=MAKE(k,a,meta);assert idx
 data=[]
 try:
  for i in range(200):
   while True:
    p,q=sorted(R.sample(ps,2));n=p*q
    if n.bit_length()==bits:break
   ns=str(n).encode();v=(D*1)();assert MUL(ns,str(p).encode(),str(q).encode(),10000,v)==1
   row=dict(id=i,verify_us=v[0]);out=C.create_string_buffer(1500);times=(D*1)();st=(LL*4)()
   for mode,name in [(0,'tree'),(1,'interval'),(2,'residue')]:
    assert Q(idx,ns,mode,30,out,st,times)==1 and int(out.value) in (p,q)
    row[name+'_us']=times[0];row[name+'_stats']=list(st)
   out2=C.create_string_buffer(1500);assert PAIR(idx,ns,30,out,out2,st,times)==1 and sorted((int(out.value),int(out2.value)))==[p,q]
   row["pair_us"]=times[0];row["pair_stats"]=list(st)
   data.append(row)
 finally:DEL(idx)
 return dict(bits=bits,primes=k,pairs=comb(k,2),generation_us=gu,prep_combined_us=meta[0],residue_masks_bytes=meta[1],prime_bytes=meta[2],tree_bytes=meta[3],queries=data)
def main():
 rows=[]
 for bits in (64,128,256,512,1024,2048,3072,4096):
  r=test(bits);rows.append(r);x=r['queries'];(P/'resultados_pool_pair.json').write_text(json.dumps(rows,indent=2))
  print(bits,'tree/interval/residue/verify us',[round(S.median(z[k+'_us'] for z in x),3) for k in ('tree','interval','residue','pair','verify')],'categories',[round(S.mean(z['pair_stats'][i] for z in x),2) for i in range(4)],flush=True)
if __name__=='__main__':main()
