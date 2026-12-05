from bench_prepared import fac2,PRE,D,C,P
import json,statistics
def main():
 a=json.load(open(P/'resultados_primos.json'));out=[];m=(D*2)();PRE(m)
 for bits in sorted(set(x['bits'] for x in a)):
  group=[x for x in a if x['bits']==bits and x['kind']=='independent']
  for x in group:
   n,p,q=map(int,(x['n'],x['p'],x['q']));r=fac2(n,1,65536,250)
   if r['solved']:assert r['factor'] in (p,q)
   out.append(dict(bits=bits,id=x['id'],old=x['portfolio'],new=r,verify_us=x['verify_product_us']))
  q=[x for x in out if x['bits']==bits];print(bits,sum(x['new']['solved'] for x in q),'/',len(q),flush=True);(P/'resultados_independent_prepared.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
