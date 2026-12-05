from bench_rsa import *
L=C.CDLL(str(P/'librsa_lab2.so'))
F2=L.prepared_factor_test;F2.argtypes=F.argtypes;F2.restype=I
PRE=L.prepare_residue;PRE.argtypes=[C.POINTER(D)];PRE.restype=I
def fac2(n,mode,interval,budget):
 a=C.create_string_buffer(1500);st=(LL*5)();tm=(D*1)();res=F2(str(n).encode(),mode,interval,budget,a,st,tm);assert res>=0
 r=dict(solved=bool(res),us=tm[0],square_tests=st[0],distance_advanced=st[1],wheel_residues=st[2],rho_steps=st[3],route=st[4])
 if res:r['factor']=int(a.value)
 return r
def main():
 out=[];meta=(D*2)();mod=PRE(meta);x=json.load(open(P/'resultados_primos.json'))
 # Test same instances, and compute fresh conventional and prepared times.
 for r in x:
  if r['kind'] not in ('very_close','moderately_close'):continue
  n,p,q=map(int,(r['n'],r['p'],r['q']));rep=5
  b=[fac(n,0,100000,300) for _ in range(rep)];a=[fac2(n,0,100000,300) for _ in range(rep)]
  assert all(y['solved'] and y['factor'] in (p,q) for y in b+a)
  b=sorted(b,key=lambda y:y['us'])[rep//2];a=sorted(a,key=lambda y:y['us'])[rep//2]
  out.append(dict(bits=r['bits'],kind=r['kind'],id=r['id'],actual_steps=r['actual_steps'],baseline=b,prepared=a,speedup=b['us']/a['us'],check_reduction=b['square_tests']/a['square_tests']))
 (P/'resultados_preparados.json').write_text(json.dumps(dict(mod=mod,prepare_us=meta[0],memory_bytes=meta[1],cases=out),indent=2))
 for bits in (48,128,512,1024,2048,3072,4096):
  a=[r for r in out if r['bits']==bits and r['kind']=='moderately_close']
  print(bits,'speedup',round(S.median(r['speedup'] for r in a),2),'checks',round(S.median(r['check_reduction'] for r in a),2),'solve us',round(S.median(r['prepared']['us'] for r in a),2),flush=True)
 print('prep ms',meta[0]/1000,'memory MB',meta[1]/1e6,flush=True)
if __name__=='__main__':main()
