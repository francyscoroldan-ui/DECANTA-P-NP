from pathlib import Path
import subprocess,random,json,time
p=Path(__file__).parent;R=random.Random(6062026);out=[]
w,t=json.load(open(p/'caso_suma_50.json'))
cases=[(w,t,'historical')]+[([],0,'new') for _ in range(4)]
for i,(ws,t,mode) in enumerate(cases):
 if not ws:
  n=(52,54,56,58)[i-1];ws=[R.randrange(10**14,10**15) for _ in range(n)];t=sum(v for v in ws if R.randrange(2))
 n=len(ws);M=max(64,1<<max(0,(n+1)//2-17));inp=' '.join(map(str,[n,t,*ws]))+'\n'
 rr=subprocess.run([str(p/'subset6'),str(M),'10'],input=inp,text=True,capture_output=True,check=True,timeout=15)
 r=json.loads(rr.stdout);r.update(n=n,mode=mode,weights=ws,target=t)
 if r['status']=='solved':assert sum(w for j,w in enumerate(ws) if r['witness_mask']>>j&1)==t
 out.append(r);(p/'resultados_subset6.json').write_text(json.dumps(out,indent=2));print(n,r['status'],r['total_us']/1e6,r['categories_checked'],M,r['approx_peak_payload_bytes'],flush=True)
