import json,random,time,statistics,sys
from pathlib import Path
from itertools import product,combinations
from decanta import *
import ctypes as C
import planner as p
import generador_v1 as old
ROOT=Path(__file__).parent
NATIVE=p.bind('native_index_query',[p.I,p.I,p.I,p.PU,p.I,p.P,p.P,p.P,p.P,p.P,p.I,p.P,p.PB,p.P,p.I])
def native_args(index,extra,bits):
    mode=[];rows=[]
    for c in extra:
        miss=p.u.missing_bool(len(c.vs),c.allowed) if index.q==2 else None
        if miss is not None:mode.append(1);rows.append(miss)
        elif len(c.vs)==2 and len(c.allowed)==index.q*(index.q-1) and all(a!=b for a,b in c.allowed):
            mode.append(2);rows.append([])
        else:mode.append(0);rows.append([x for a in c.allowed for x in a])
    vo,vs=p.pack(c.vs for c in extra);ro,vals=p.pack(rows)
    return index.n,index.q,len(index.s),bits,len(extra),vo,vs,ro,vals,p.arr(mode)
def native_measure(args,cap,solutions,reps=500):
    first=p.I(-1);ts=[];w=(p.I*args[0])()
    for _ in range(3):
        t=time.perf_counter_ns();cnt=NATIVE(*args,cap,C.byref(first),solutions,w,reps);ts.append((time.perf_counter_ns()-t)/reps/1e3)
    return statistics.median(ts),cnt,first.value,list(w)

class Index:
    """All base solutions indexed as bitsets, no future query constraints."""
    def __init__(self,n,q,base,cap=250000):
        self.n=n;self.q=q
        m=MDD(n,q,graph_order(n,base),cap=300000,apply_cap=2000000)
        root=m.compile(base);count=m.count(root)
        if count>cap:raise Budget("base catalogue count")
        # Enumerate paths and skipped decisions; local tables are encoded once.
        a=[0]*n;solutions=[]
        def walk(node,k):
            if node==0:return
            if k==n:solutions.append(bytes(a));return
            lv,children=m.nodes[node] if node>1 else (n,())
            for v in range(q):
                a[m.order[k]]=v
                walk(children[v] if lv==k else node,k+1)
        walk(root,0);assert len(solutions)==count
        bs=[bytearray((count+7)//8) for _ in range(n*q)]
        for i,a in enumerate(solutions):
            for j,v in enumerate(a):bs[j*q+v][i>>3]|=1<<(i&7)
        self.bs=[int.from_bytes(a,'little') for a in bs];self.s=solutions;self.full=(1<<count)-1
        self.bytes=sum(sys.getsizeof(b) for b in self.bs)+sum(sys.getsizeof(a) for a in self.s)+sys.getsizeof(self.s)
        self.nodes=len(m.nodes)
    def atom(self,c):
        q=self.q;bs=self.bs
        if len(c.vs)==1:
            return sum(bs[c.vs[0]*q+a[0]] for a in c.allowed)
        if q==2:
            miss=p.u.missing_bool(len(c.vs),c.allowed)
            if miss is not None:
                m=self.full
                for v,x in zip(c.vs,miss):m&=bs[v*q+x]
                return self.full^m
        if len(c.vs)==2 and len(c.allowed)==q*(q-1) and all(a!=b for a,b in c.allowed):
            i,j=c.vs;mask=0
            for v in range(q):mask|=bs[i*q+v]&bs[j*q+v]
            return self.full^mask
        mask=0
        for a in c.allowed:
            m=self.full
            for v,x in zip(c.vs,a):m&=bs[v*q+x]
            mask|=m
        return mask
    def query(self,extra):
        mask=self.full
        for c in extra:
            mask&=self.atom(c)
            if not mask:break
        count=mask.bit_count()
        w=self.s[(mask&-mask).bit_length()-1] if count else None
        return count,w
def avg(fn,reps=30):
    ts=[]
    for _ in range(3):
        t=time.perf_counter_ns()
        for i in range(reps):y=fn()
        ts.append((time.perf_counter_ns()-t)/reps/1e3)
    return statistics.median(ts),y
def main():
    # Exactly reproduce original random streams, including 100 oracle cases.
    old.rng.seed(old.SEED);assert old.oracle_test()==100
    groups=[('sudoku_4x4',16,4,*old.sudoku())]
    for name,fn,q,sizes in [('3-SAT',old.sat_base,2,(12,18,24)),('coloracion_3',old.color_base,3,(8,12,16)),('cobertura_exacta',old.cover_base,2,(12,18,24))]:
        for n in sizes:groups.append((name,n,q,*fn(n)))
    expected=json.load(open(ROOT/'resultados_v1.json'))
    rows=[];meta=[]
    for (family,n,q,base,queries),g in zip(groups,expected['groups']):
        t=time.perf_counter_ns();ind=Index(n,q,base);pre=(time.perf_counter_ns()-t)/1e3
        assert len(ind.s)==g['base_count']
        t=time.perf_counter_ns();blocks=(len(ind.s)+63)//64;bits=p.arr(((b>>(64*i))&((1<<64)-1) for b in ind.bs for i in range(blocks)),p.U);solutions=p.arr((v for a in ind.s for v in a),p.B);pre+=(time.perf_counter_ns()-t)/1e3
        meta.append(dict(family=family,n=n,q=q,base_count=len(ind.s),index_bytes=ind.bytes+C.sizeof(bits)+C.sizeof(solutions),prepare_us=pre,diagram_nodes=ind.nodes))
        for i,(extra,ref) in enumerate(zip(queries,g['rows'])):
            dt,(cnt,a)=avg(lambda:ind.query(extra));assert min(cnt,2)==ref['reference_category']
            if ref['cold'].get('count') is not None:assert cnt==ref['cold']['count']
            t=time.perf_counter_ns();args=native_args(ind,extra,bits);qprep=(time.perf_counter_ns()-t)/1e3
            nd,nc,ix,wa=native_measure(args,1,solutions);ne,ec,ei,wb=native_measure(args,len(ind.s)+1,solutions,100)
            assert nc==min(cnt,1) and ec==cnt
            if cnt:assert verify(wa,base+extra,n,q) and verify(wb,base+extra,n,q)
            r=dict(family=family,n=n,q=q,id=i,expected=ref['reference_category'],count=cnt,query_us=dt,prep_us=pre,query_compile_us=qprep,native_decision_us=nd,native_exact_count_us=ne)
            if cnt:
                assert verify(a,base+extra,n,q)
                native=p.table_verifier(n,q,base+extra);out=p.arr(a)
                t=time.perf_counter_ns();assert p.VTAB(*native,out,500)==500;r['native_verify_us']=(time.perf_counter_ns()-t)/500/1e3
                r['python_verify_us']=avg(lambda:verify(a,base+extra,n,q))[0]
                r['ratio_native']=dt/r['native_verify_us'];r['ratio_python']=dt/r['python_verify_us'];r['native_decision_ratio']=nd/r['native_verify_us'];r['native_count_ratio']=ne/r['native_verify_us']
            rows.append(r)
        print(family,n,len(ind.s),round(pre/1000,2),'ms prep',len(queries),'queries',flush=True)
    json.dump(dict(groups=meta,cases=rows),open(ROOT/'resultados_conocimiento.json','w'),indent=2)
    print('queries',len(rows),'all correct')
if __name__=='__main__':main()
