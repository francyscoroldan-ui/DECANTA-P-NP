from pathlib import Path
import subprocess,random,json,time
p=Path(__file__).parent;R=random.Random(6062027);out=[]
for n,mode in [(60,'balanced'),(62,'balanced'),(64,'balanced'),(60,'sparse_12')]:
 ws=[R.randrange(10**14,10**15) for _ in range(n)]
 ids=R.sample(range(n),12) if mode=='sparse_12' else [i for i in range(n) if R.randrange(2)]
 t=sum(ws[j] for j in ids);M=max(64,1<<max(0,(n+1)//2-17))
 inp=' '.join(map(str,[n,t,*ws]))+'\n';rr=subprocess.run([str(p/'subset6'),str(M),'10'],input=inp,text=True,capture_output=True,check=True,timeout=15)
 r=json.loads(rr.stdout);r.update(n=n,mode=mode,weights=ws,target=t)
 if r['status']=='solved':assert sum(w for j,w in enumerate(ws) if r['witness_mask']>>j&1)==t
 out.append(r);(p/'resultados_subset_more.json').write_text(json.dumps(out,indent=2));print(n,mode,r['status'],round(r['total_us']/1e6,3),r['categories_checked'],M,r['approx_peak_payload_bytes'],flush=True)
