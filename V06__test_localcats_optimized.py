from native_tests import *
from collections import defaultdict
L=C.CDLL(str(ROOT/'liblocalcats.so'));F=L.clustered;F.argtypes=[I,I,I,P,P,P,P,P,I,P,LL];F.restype=I
def group_rules(n,q,base,cap=4096,max_rules=4):
    # Merge only when the actual compact support masks cost no more than
    # the separate masks. Atomic inequality categories are already compact.
    def isneq(c):
        return len(c.vs)==2 and len(c.allowed)==q*(q-1) and all(a!=b for a,b in c.allowed)
    def cost(c):
        return len(c.vs)*max(1,(len(c.allowed)+63)//64)
    def join(a,b):
        v=tuple(sorted(set(a.vs)|set(b.vs)));p=[v.index(i) for i in a.vs];z=[v.index(i) for i in b.vs];x=set(a.allowed);y=set(b.allowed)
        allowed=tuple(t for t in product(range(q),repeat=len(v)) if tuple(t[i] for i in p) in x and tuple(t[i] for i in z) in y)
        return Constraint(v,allowed)
    todo=set(range(len(base)));scopes=[set(c.vs) for c in base];inc=[set() for _ in range(n)]
    for j,c in enumerate(base):
        for v in c.vs:inc[v].add(j)
    special={j for j,c in enumerate(base) if isneq(c)}
    out=[]
    while todo:
        i=min(todo);todo.remove(i);cur=base[i]
        if i in special:out.append(cur);continue
        for k in range(max_rules-1):
            vs=set(cur.vs)
            opts=(set.union(*(inc[v] for v in vs)) if vs else set())&todo-special
            opts=[j for j in opts if q**len(vs|scopes[j])<=min(cap,512)]
            accepted=False
            for j in sorted(opts,key=lambda j:(len(scopes[j]-vs),-len(scopes[j]&vs),j))[:8]:
                c=join(cur,base[j])
                if cost(c)<=cost(cur)+cost(base[j]):
                    todo.remove(j);cur=c;accepted=True;break
            if not accepted:break
        out.append(cur)
    return out
def compile_rules(n,q,cs):
    typ=[];rr=[]
    for c in cs:
        neq=len(c.vs)==2 and len(c.allowed)==q*(q-1) and all(a!=b for a,b in c.allowed)
        typ.append(neq);rr.append([] if neq else [v for a in c.allowed for v in a])
        if not neq:assert len(c.allowed)<=4096
    off,vs=pack(c.vs for c in cs);ro,rows=pack(rr)
    return n,q,len(cs),arr(off),arr(vs),arr(ro),arr(rows),arr(typ)
def solve(n,q,cs,ms=1000):
    t=now();args=compile_rules(n,q,cs);prep=elapsed(t);a=(I*n)();st=(C.c_longlong*2)()
    t=now();ans=F(*args,ms,a,st);dt=elapsed(t)
    return ans,list(a),dict(us=dt,encode_us=prep,nodes=st[0],checks=st[1])
def group(f,n,q,b,e,ref=None,order=None):
    t=now();bc=group_rules(n,q,b);pre=elapsed(t)
    r=dict(family=f,n=n,q=q,base_rules=len(b),groups=len(bc),prepare_us=pre,payload_bytes=mem(bc),queries=[])
    for i,x in enumerate(e):
        try:w,_=reference(n,q,b+x,limit=1,cap=50000);expected=int(bool(w))
        except Budget:expected=None
        ans,a,z=solve(n,q,bc+x,1200);assert ans<0 or expected is None or ans==expected,(f,n,i,ans,expected)
        if ans==1:assert verify(a,b+x,n,q)
        # Fallback baseline without grouping, independent reference still checked.
        ans0,a0,z0=solve(n,q,b+x,1200);assert ans0<0 or expected is None or ans0==expected
        if ans0==1:assert verify(a0,b+x,n,q)
        if ans>=0 and ans0>=0:assert ans==ans0
        z.update(id=i,ans=ans,expected=expected,baseline_ans=ans0,baseline=z0,verified=ans==1 or (ans==0 and expected==0))
        r['queries'].append(z)
    print(f,n,len(b),len(bc),sum(x['ans']>=0 for x in r['queries']),len(e),flush=True)
    return r
def main():
    rows=[]
    def save(f,n,q,b,e,ref=None,order=None):
        r=group(f,n,q,b,e,ref,order);rows.append(r);(ROOT/'resultados_localcats_optimized.json').write_text(json.dumps(rows,indent=2))
    # Same generators as adaptive6 up to failure cases, preserving RNG.
    for f,n,q,b,e,ref,o in old_groups():pass
    for fn,sizes in [(latin,(3,4)),(nonogram,(4,6,8)),(hamilton,(6,8,10)),(match,(6,10)),(parity,(6,12)),(triangle,(8,20))]:
        for k in sizes:fn(k)
    for f,fn,q,sizes in [('3-SAT',old.sat_base,2,(30,36,42,)),('coloracion_3',old.color_base,3,(20,28,40)),('cobertura_exacta',old.cover_base,2,(30,42,60))]:
        for n in sizes:
            b,e=fn(n)
            if (f,n)==('3-SAT',42):save(f,n,q,b,e)
    save(*latin(5))
    for k in (10,12,14):nonogram(k)
    save(*hamilton(12))
    match(12);save(*match(16))
    # Further difficulty in fresh, higher dimensions.
    for f,fn,q,sizes in [('3-SAT',old.sat_base,2,(60,80)),('coloracion_3',old.color_base,3,(60,80)),('cobertura_exacta',old.cover_base,2,(90,120))]:
        for n in sizes:
            b,e=fn(n);save(f,n,q,b,e)
if __name__=='__main__':main()
