from native_tests import *
nlib=C.CDLL(str(ROOT/'libadaptive6.so'))
NAV6=nlib.adaptive6;NAV6.argtypes=[I,I,I,I,P,P,P,I,PU,P,P,PU,P,I,LL];NAV6.restype=I
def go(ind,ex,native=True,rep=30):
    args=native_setup(ind);args6=(*args[:3],len(ind.nodes),*args[3:]);a=query_args(ind,ex);out=(I*ind.n)();st=(C.c_longlong*3)()
    dt,dc,ans=native_time(lambda r:NAV6(*args6,*a,out,r,st),rep)
    return dt,dc,ans,list(out),list(st)
def test(f,n,q,b,e,ref,order,stage):
    tt=now();r=dict(family=f,n=n,q=q,stage=stage,queries=[])
    try:ind=Categories(n,q,b,order,cap=300000)
    except Budget as er:return dict(r,status='budget',reason=str(er),prepare_us=elapsed(tt))
    r.update(status='ok',prepare_us=elapsed(tt),nodes=len(ind.nodes),count=ind.count,bytes=mem((ind.nodes,ind.order,ind.unique)))
    a=native_setup(ind);a6=(*a[:3],len(ind.nodes),*a[3:])
    for j,ex in enumerate(e):
        expected=None
        if ref:expected=int(ref[j]['reference_category']>0)
        else:
            try:x,_=reference(n,q,b+ex,limit=1,cap=100000);expected=int(bool(x))
            except Budget:pass
        if any(len(c.allowed)>64 for c in ex):
            t=now()
            try:
                found,w,_=ind.query(ex,False);dt=elapsed(t)
                assert expected is None or found==expected
                if found:assert verify(w,b+ex,n,q)
                z=dict(id=j,ans=found,expected=expected,us=dt,first_us=dt,route="symbolic_overlay")
                if found:
                    vv,_,_=bench(lambda:verify(w,b+ex,n,q),100);z.update(verify_us=vv,ratio=dt/vv)
            except Budget: z=dict(id=j,ans=-1,expected=expected,us=elapsed(t),route="symbolic_overlay")
            r['queries'].append(z);continue
        y=query_args(ind,ex);out=(I*n)();stats=(C.c_longlong*3)()
        t=now();ans=NAV6(*a6,*y,out,1,stats);first=elapsed(t)
        ws=list(out);dt=first
        if ans>=0 and first<100000:dt,dc,ans=native_time(lambda k:NAV6(*a6,*y,out,k,stats),30);ws=list(out)
        if ans>=0 and expected is not None:assert ans==expected,(f,n,j,ans,expected)
        if ans==1:assert verify(ws,b+ex,n,q)
        z=dict(id=j,ans=ans,expected=expected,us=dt,first_us=first,nodes=stats[0],passes=stats[1],route=stats[2])
        if ans==1:
            va=verifier(n,q,b+ex);vv,_,v=native_time(lambda k:V(*va,out,k),1000);assert v==1000;z.update(verify_us=vv,ratio=dt/vv)
        # V5 decision on same prepared representation, on the same run
        if stage=='regression':
            out5=(I*n)();s5=(C.c_longlong*3)()
            dt5,dc5,v5=native_time(lambda k:NAV(*a,*y,out5,k,s5),30)
            assert v5==expected and (not v5 or verify(out5,b+ex,n,q))
            z.update(v5_us=dt5,improvement=dt5/dt,v5_nodes=s5[0])
        r['queries'].append(z)
    return r
def main():
    rows=[]
    def save(r):
        rows.append(r);(ROOT/'resultados_adaptive6.json').write_text(json.dumps(rows,indent=2));print(r['stage'],r['family'],r['n'],r['status'],r.get('nodes'),len(r['queries']),flush=True)
    for f,n,q,b,e,ref,o in old_groups():save(test(f,n,q,b,e,ref,o,'regression'))
    for fn,sizes in [(latin,(3,4)),(nonogram,(4,6,8)),(hamilton,(6,8,10)),(match,(6,10)),(parity,(6,12)),(triangle,(8,20))]:
        for k in sizes:save(test(*fn(k),'regression'))
    for f,fn,q,sizes in [('3-SAT',old.sat_base,2,(30,36,42)),('coloracion_3',old.color_base,3,(20,28,40)),('cobertura_exacta',old.cover_base,2,(30,42,60))]:
        for n in sizes:
            b,e=fn(n);save(test(f,n,q,b,e,None,None,'harder'))
    for fn,sizes in [(latin,(5,)),(nonogram,(10,12,14)),(hamilton,(12,)),(match,(12,16)),(parity,(24,40)),(triangle,(50,100))]:
        for k in sizes:
            try:save(test(*fn(k),'harder'))
            except Budget:pass
if __name__=='__main__':main()
