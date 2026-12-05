import subprocess,json,time,pathlib,resource,statistics
p=pathlib.Path(__file__).parent
def run(name,args,inp,timeout):
    a=time.perf_counter_ns();r=subprocess.run([str(p/name),*args],input=inp,text=True,capture_output=True,check=True,timeout=timeout);return (time.perf_counter_ns()-a)/1e6,r.stdout
w,t=json.load(open(p/'caso_suma_50.json'));inp=' '.join(map(str,[len(w),t,*w]))+'\n'
new=[]
for i in range(3):
    ms,o=run('subset_categories',[],inp,23);r=json.loads(o);assert r['status']=='solved' and sum(v for j,v in enumerate(w) if r['witness_mask']>>j&1)==t;r['wall_including_process_ms']=ms;new.append(r)
# baseline from V4, independent process same host and same input.
ms,o=run('mitm_ext',['30000'],inp,36)
lines=o.splitlines();verified=lines[0]=='1' and sum(v*int(b) for v,b in zip(w,lines[1].split()))==t
r=dict(category=new,baseline=dict(status=lines[0],verified=verified,wall_ms=ms,allocated_pair_capacity_bytes=16*(1<<25)))
(p/'comparacion_suma50.json').write_text(json.dumps(r,indent=2));print(r,flush=True)
# Repeat the actual hard V4 nonogram with whole-line categories.
n,cs=json.load(open(p/'caso_regular_2500.json'));inp=f'{n} {len(cs)}\n'+''.join(' '.join(map(str,[len(v),len(c),*v,*c]))+'\n' for v,c in cs)
ms,o=run('nonogram_categories',['8000','4'],inp,12)
lines=o.splitlines();st=list(map(int,lines[0].split()));r=dict(status={0:'budget',1:'solved',-1:'unsat'}[st[0]],nodes=st[1],checks=st[2],probes=st[3],line_splits=st[4],wall_ms=ms)
if st[0]==1:
    from categorias import runs
    a=list(map(int,lines[1].split()));assert all(runs([a[i] for i in v])==tuple(c) for v,c in cs);r['verified']=True
(p/'resultado_nonograma50_categorias.json').write_text(json.dumps(r,indent=2));print(r,flush=True)
