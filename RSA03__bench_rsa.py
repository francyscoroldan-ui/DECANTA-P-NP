"""Controlled synthetic math experiment. No external keys accepted by the harness."""
import ctypes as C,random,math,statistics as S,time,json
from pathlib import Path
P=Path(__file__).parent;lib=C.CDLL(str(P/'librsa_lab.so'))
I=C.c_int;U=C.c_ulong;LL=C.c_longlong;D=C.c_double;SBUF=C.c_char_p
def bind(n,args):
 f=getattr(lib,n);f.argtypes=args;f.restype=I;return f
GEN=bind('sample_pair',[I,I,U,U,SBUF,SBUF]);F=bind('factor_test',[SBUF,I,U,I,SBUF,C.POINTER(LL),C.POINTER(D)]);V=bind('verify_factors',[SBUF,SBUF,SBUF,I,C.POINTER(D)])
R=random.Random(20261205)
def gen(bits,kind,distance=0):
 a=C.create_string_buffer(1500);b=C.create_string_buffer(1500);seed=R.getrandbits(63)
 t=time.perf_counter_ns();assert GEN(bits,kind,seed,distance,a,b)==1,(bits,kind,distance);gen_us=(time.perf_counter_ns()-t)/1000
 p,q=int(a.value),int(b.value);n=p*q;assert n.bit_length()==bits and p!=q
 return n,p,q,seed,gen_us
def fac(n,mode,interval,budget):
 a=C.create_string_buffer(1500);st=(LL*5)();tm=(D*1)();res=F(str(n).encode(),mode,interval,budget,a,st,tm);assert res>=0
 r=dict(solved=bool(res),us=tm[0],square_tests=st[0],distance_advanced=st[1],wheel_residues=st[2],rho_steps=st[3],route=st[4])
 if res:r['factor']=int(a.value)
 return r
def val(n,p,q):
 st=(D*2)();assert V(str(n).encode(),str(p).encode(),str(q).encode(),10000,st)==1
 return st[0],st[1]
def check(r,p,q):
 if r['solved']:assert r['factor'] in (p,q)
def main():
 # The retained run follows 25 SIQS generator draws; replay that exact seed stream.
 R.seed(20261205)
 for _ in range(25):R.getrandbits(63)
 sizes=(32,48,64,80,96,112,128,160,192,256,384,512,768,1024,1536,2048,3072,4096);rows=[]
 for bits in sizes:
  for kind,name,reps in [(0,'independent',12),(1,'very_close',8),(2,'moderately_close',12)]:
   if bits<48 and kind==2:continue
   for i in range(reps):
    # Balanced, synthetic primes, moderate gaps sampled across four step scales.
    distance=(256,1024,8192,65536)[i%4] if kind==2 else 0
    n,p,q,seed,gu=gen(bits,kind,distance);a=math.isqrt(n);actual=(p+q)//2-(a+(a*a<n))
    r=dict(bits=bits,kind=name,id=i,seed=seed,actual_steps=actual if actual<2**63 else str(actual),gen_us=gu,n=str(n),p=str(p),q=str(q))
    if kind==2:
     baseline=fac(n,0,100000,350);new=fac(n,1,100000,350);check(baseline,p,q);check(new,p,q);r.update(baseline=baseline,wheel=new,portfolio=new)
    else:
     # For all independent keys use the same fixed budget and known interval.
     new=fac(n,2,65536,250);check(new,p,q);r['portfolio']=new
    v,vp=val(n,p,q);r.update(verify_product_us=v,verify_probable_primes_us=vp)
    if new['solved']:
     d=pow(65537,-1,math.lcm(p-1,q-1));m=42;ct=pow(m,65537,n);assert pow(ct,d,n)==m;r['rsa_roundtrip']=True
    rows.append(r)
   group=rows[-reps:];solved=[z for z in group if z['portfolio']['solved']]
   (P/'resultados_primos.json').write_text(json.dumps(rows,indent=2))
   print(bits,name,len(solved),'/',reps,'median solved us',round(S.median(z['portfolio']['us'] for z in solved),2) if solved else '-',flush=True)
if __name__=='__main__':main()
