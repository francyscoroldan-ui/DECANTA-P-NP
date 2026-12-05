"""New targets/RHS, not solutions cached in advance."""
import planner as p,benchmark as b
from pathlib import Path
import random,statistics,time,ctypes as C,json,math
ROOT=Path(__file__).parent
SUMS=[];AFF=[]
def collect(f,l,n,q,cs,expected,limit=1,oracle='',target=None,knowledge=None):
    # No solve; recover inputs for independently generated new questions.
    if f in ('Suma de subconjuntos','Subset sum'):
        a=p.u.recover_sum(n,cs);assert a
        SUMS.append((b.stage,f,l,a[0],a[1],expected))
    elif f in ('Parity','CNF affine'):
        cls=p.u.cnf(n,cs)
        eq=p.affine_from_cnf(cls) if cls is not None else p.affine_equations(cs)
        assert eq is not None
        AFF.append((b.stage,f,l,n,eq))
    return {'status':'capture'}
build=p.lib.sum_index_build;build.argtypes=[p.I,p.PU,p.I,p.LL];build.restype=C.c_void_p
delete=p.lib.sum_index_delete;delete.argtypes=[C.c_void_p];delete.restype=None
query=p.bind('sum_index_query',[C.c_void_p,p.U,p.P,p.I])
def timing(fn,reps):
    ts=[]
    for _ in range(3):
        t=time.perf_counter_ns();val=fn(reps);ts.append((time.perf_counter_ns()-t)/reps/1e3)
    return statistics.median(ts),val
def half(ws):
    s=[0]
    for w in ws:s += [x+w for x in s]
    return s
def sum_tests():
    R=random.Random(9401);out=[];meta=[]
    for stage,f,l,ws,target,e in SUMS:
        a=p.arr(ws,p.U);st=(C.c_longlong*2)();t=time.perf_counter_ns();ind=build(len(ws),a,5000,st);prep=(time.perf_counter_ns()-t)/1e3
        m=dict(stage=stage,family=f,label=l,items=len(ws),sum=sum(ws),prepare_us=prep,index_bytes=st[1],route=st[0],built=bool(ind));meta.append(m)
        if not ind:continue
        try:
            # Independent exact oracle, and new targets chosen only after the index exists.
            mid=len(ws)//2;left=set(half(ws[:mid]));right=half(ws[mid:])
            targets=[target]+[sum(x for x in ws if R.randrange(2)) for i in range(5)]+[R.randrange(sum(ws)+1) for i in range(5)]
            for j,tgt in enumerate(targets):
                expect=any(tgt-s in left for s in right)
                if j==0:assert expect==bool(e)
                w=(p.I*len(ws))()
                us,c=timing(lambda k:query(ind,tgt,w,k),2000);assert (c==2000)==expect
                r=dict(stage=stage,label=l,items=len(ws),route=st[0],query=j,target=tgt,expected=int(expect),query_us=us)
                if expect:
                    assert sum(v*x for v,x in zip(w,ws))==tgt
                    ver,num=timing(lambda k:p.VSUB(len(ws),a,tgt,w,k),5000);assert num==5000
                    r.update(verify_us=ver,ratio=us/ver)
                out.append(r)
            print('sum index',stage,l,st[0],round(prep/1000,1),'ms',st[1],flush=True)
        finally:delete(ind)
    return dict(groups=meta,queries=out)
class AffineIndex:
    def __init__(self,n,eq):
        self.n=n;self.masks=[a for a,b in eq];basis={};dependencies=[]
        for j,a in enumerate(self.masks):
            r=1<<j
            while a:
                v=a.bit_length()-1
                if v not in basis:basis[v]=(a,r);break
                b,z=basis[v];a^=b;r^=z
            if not a:dependencies.append(r)
        self.pivots=sorted(basis.items());self.dependencies=dependencies
    def solve(self,rhs):
        for p in self.dependencies:
            if (p&rhs).bit_count()&1:return None
        x=0
        for i,(a,r) in self.pivots:
            if ((a&x).bit_count()^(r&rhs).bit_count())&1:x|=1<<i
        return x
    def verify(self,rhs,x):
        # Output x is a complete n-bit assignment. Compare same representation.
        return all(((a&x).bit_count()&1)==((rhs>>i)&1) for i,a in enumerate(self.masks))
def affine_tests():
    R=random.Random(5158);out=[];meta=[]
    for stage,f,l,n,eq in AFF:
        t=time.perf_counter_ns();ind=AffineIndex(n,eq);pre=(time.perf_counter_ns()-t)/1e3
        meta.append(dict(stage=stage,label=l,n=n,equations=len(eq),rank=len(ind.pivots),prepare_us=pre,bytes=b.plan_bytes((ind.pivots,ind.dependencies,ind.masks))))
        for j in range(10):
            a=R.getrandbits(n);rhs=sum(((m&a).bit_count()&1)<<i for i,m in enumerate(ind.masks))
            if j%2 and ind.dependencies:rhs^=1<<(ind.dependencies[0]&-ind.dependencies[0]).bit_length()-1
            expect=not(j%2 and ind.dependencies)
            def solve_k(k):
                for _ in range(k):x=ind.solve(rhs)
                return x
            us,x=timing(solve_k,50);assert (x is not None)==expect
            r=dict(stage=stage,label=l,n=n,query=j,expected=int(expect),query_us=us)
            if expect:
                assert ind.verify(rhs,x)
                def check(k):
                    for _ in range(k):z=ind.verify(rhs,x)
                    return z
                v,z=timing(check,50);assert z;r.update(verify_us=v,ratio=us/v)
            out.append(r)
        print('affine index',n,'prep ms',round(pre/1000,2),flush=True)
    return dict(groups=meta,queries=out)
if __name__=='__main__':
    b.run_case=collect
    # Exact generators: base oracles rerun, no witness used.
    b.repeat_original();b.repeat_stress();b.repeat_level(2);b.repeat_level(3)
    x=sum_tests();y=affine_tests()
    json.dump(dict(subset=x,affine=y),open(ROOT/'resultados_indice_reutilizable.json','w'),indent=2)
