from categorias import *
import ctypes as C
I=C.c_int;P=C.POINTER(I);U=C.c_uint64;PU=C.POINTER(U);LL=C.POINTER(C.c_longlong)
lib=C.CDLL(str(ROOT/'libcategories.so'))
def arr(x,t=I):
    v=list(x);return (t*len(v))(*v)
def bind(name,args):
    f=getattr(lib,name);f.argtypes=args;f.restype=I;return f
NAV=bind('navigate',[I,I,I,P,P,P,I,PU,P,P,PU,P,I,LL])
V=bind('verify_tables',[I,I,I,P,P,P,PU,P,I])
SUD=bind('sudoku_cat',[P,I,P,LL])
SVER=bind('sudoku_check',[P,P,I])
def pack(rows):
    offsets=[0];allrows=[]
    for r in rows:allrows.extend(r);offsets.append(len(allrows))
    return offsets,allrows
def native_setup(ind):
    q=ind.q
    return (ind.n,q,ind.root,arr(k for k,c in ind.nodes),arr(x for k,c in ind.nodes for x in (c or [0]*q)),arr(ind.order))
def query_args(ind,ex):
    q=ind.q;n=ind.n;rank={v:k for k,v in enumerate(ind.order)};inc=[[] for _ in range(n)];initial=[]
    for i,c in enumerate(ex):
        assert len(c.allowed)<=64
        initial.append((1<<len(c.allowed))-1)
        for j,v in enumerate(c.vs):
            masks=[0]*q
            for k,row in enumerate(c.allowed):masks[row[j]]|=1<<k
            inc[rank[v]].append((i,masks))
    off,flat=pack(inc)
    return (len(ex),arr(initial,U),arr(off),arr(i for i,m in flat),arr((x for i,m in flat for x in m),U))
def verifier(n,q,cs):
    def code(a):
        x=0
        for v in a:x=x*q+v
        return x
    off,vs=pack(c.vs for c in cs);ro,a=pack(sorted(code(r) for r in c.allowed) for c in cs)
    return (n,q,len(cs),arr(off),arr(vs),arr(ro),arr(a,U))
def native_time(fn,reps):
    w=[];cpu=[]
    for _ in range(3):
        t=now();c=process_time_ns();r=fn(reps);w.append(elapsed(t)/reps);cpu.append((process_time_ns()-c)/1000/reps)
    return median(w),median(cpu),r
def main():
    rows=[]
    for f,n,q,b,e,ref,order in old_groups():
        rows.append(test(f,n,q,b,e,ref,order))
    for fn,sizes in [(latin,(3,4)),(nonogram,(4,6,8)),(hamilton,(6,8,10)),(match,(6,10)),(parity,(6,12)),(triangle,(8,20))]:
        # Recreate identical generator RNG stream, untouched by old groups.
        for k in sizes:rows.append(test(*fn(k)))
    (ROOT/'resultados_native.json').write_text(json.dumps(rows,indent=2))
    sudoku=[]
    d=json.load(open(ROOT/'sudokus.json'))
    for family,ds in d.items():
        for i,z in enumerate(ds):
            g=arr(-1 if c in '.0' else int(c)-1 for c in z['puzzle']);a=(I*81)();st=(C.c_longlong*2)()
            dt,dc,ans=bench(lambda:SUD(g,2,a,st),rep=3)
            assert ans==1 and ''.join(str(j+1) for j in a)==z['solution']
            v,vc,chk=native_time(lambda r:SVER(g,a,r),2000);assert chk==2000
            sudoku.append(dict(family=family,id=i,status='ok',count=ans,us=dt,cpu_us=dc,verify_us=v,ratio=dt/v,nodes=st[0],placements=st[1]))
        print(family,len(ds),'verified',flush=True)
    (ROOT/'resultados_sudoku9.json').write_text(json.dumps(sudoku,indent=2))
def test(f,n,q,b,e,ref,order):
    ind=Categories(n,q,b,order);args=native_setup(ind)
    qs=[];row=dict(family=f,n=n,q=q,queries=qs)
    for j,ex in enumerate(e):
        c,w,_=ind.query(ex,True)
        out=(I*n)();st=(C.c_longlong*2)();t=now()
        a=query_args(ind,ex);compile_us=elapsed(t)
        dt,dc,ans=native_time(lambda r:NAV(*args,*a,out,r,st),30)
        assert ans==int(bool(c)),(f,n,j,c,ans)
        r=dict(id=j,status='ok',count=c,native_us=dt,native_cpu_us=dc,compile_us=compile_us,visited=st[0],dead=st[1])
        if ans:
            assert verify(out,b+ex,n,q)
            v_args=verifier(n,q,b+ex)
            v,vc,res=native_time(lambda rep:V(*v_args,out,rep),1000);assert res==1000
            r.update(verify_us=v,verify_cpu_us=vc,ratio=dt/v)
        qs.append(r)
    print(f,n,'direct categories',len(qs),flush=True)
    return row
if __name__=='__main__':main()
