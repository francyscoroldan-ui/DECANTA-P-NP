"""Exact finite operators; counts, not trained predictions. Python 3.10+."""
from itertools import product, permutations, combinations, groupby
from functools import lru_cache
from collections import Counter
from random import Random
from time import perf_counter_ns
from pathlib import Path
from math import prod, gcd
import json
from mdd import Constraint, rule, neq, fixed, clause, one, MDD, graph_order, verify
HERE=Path(__file__).parent
R=Random(20261205)
def bits(mask):
    while mask:
        b=mask&-mask;mask^=b;yield b.bit_length()-1
def elapsed(t):return (perf_counter_ns()-t)/1000
class Table:
    def __init__(self,c,q):
        self.vs=c.vs;self.rows=c.allowed
        self.m=(1<<len(self.rows))-1
        self.support=[[0]*q for _ in self.vs]
        for ix,a in enumerate(self.rows):
            for j,v in enumerate(a):self.support[j][v]|=1<<ix
    def live(self,d,st):
        st['checks']+=1;m=self.m
        for v,s in zip(self.vs,self.support):
            a=0
            for x in bits(d[v]):a|=s[x]
            m&=a
            if not m:break
        return m
    def filter(self,d,st):
        m=self.live(d,st)
        if not m:return False
        for v,s in zip(self.vs,self.support):
            d[v]&=sum(1<<x for x in bits(d[v]) if s[x]&m)
        return True
def join_rules(cs,q):
    unique=set();out=[]
    # exact conjunction of overlapping pairs of small relations;
    # original constraints retained; only logically implied relations added.
    for a,b in combinations(cs,2):
        if not set(a.vs)&set(b.vs):continue
        vs=tuple(sorted(set(a.vs)|set(b.vs)))
        if len(vs)>4 or q**len(vs)>256:continue
        if vs==a.vs==b.vs:continue
        ia=[vs.index(v) for v in a.vs];ib=[vs.index(v) for v in b.vs]
        sa=set(a.allowed);sb=set(b.allowed)
        c=rule(vs,q,lambda r:tuple(r[i] for i in ia) in sa and tuple(r[i] for i in ib) in sb)
        if c not in unique:unique.add(c);out.append(c)
        if len(out)>=80:break
    return out
def components(n,cs,d):
    active={i for i in range(n) if d[i].bit_count()>1};adj={i:set() for i in active}
    for c in cs:
        v=active.intersection(c.vs)
        for i in v:adj[i].update(v-{i})
    parts=[]
    while active:
        seen=set();todo=[min(active)]
        while todo:
            i=todo.pop()
            if i in seen:continue
            seen.add(i);todo.extend(adj[i]-seen)
        active-=seen;parts.append(tuple(sorted(seen)))
    return parts
def restricted(cs,d,comp):
    ids={v:i for i,v in enumerate(comp)};out=[]
    for c in cs:
        ix=[j for j,v in enumerate(c.vs) if v in ids]
        if not ix:continue
        assert all(v in ids or d[v].bit_count()==1 for v in c.vs)
        rows=set(tuple(a[j] for j in ix) for a in c.allowed if all(d[v]>>x&1 for v,x in zip(c.vs,a)))
        out.append(Constraint(tuple(ids[c.vs[j]] for j in ix),tuple(sorted(rows))))
    return out
def ve(n,q,cs,d,st):
    # exact sum-product variable elimination; counts with integer arithmetic.
    factors=[]
    for c in cs:factors.append((c.vs,{a:1 for a in c.allowed if all(d[v]>>x&1 for v,x in zip(c.vs,a))}))
    for i in range(n):factors.append(((i,),{(x,):1 for x in bits(d[i])}))
    remaining=set(range(n));constant=1
    while remaining:
        v=min(remaining,key=lambda v:(len(set().union(*(set(s) for s,f in factors if v in s))),v))
        selected=[(s,f) for s,f in factors if v in s];factors=[(s,f) for s,f in factors if v not in s]
        u=tuple(sorted(set().union(*(set(s) for s,f in selected))));out=tuple(i for i in u if i!=v)
        pos=[[u.index(i) for i in s] for s,f in selected];vi=u.index(v);new={}
        st['width']=max(st['width'],len(u));st['cells']+=prod(d[i].bit_count() for i in u)
        for a in product(*(tuple(bits(d[i])) for i in u)):
            z=1
            for (_,f),ix in zip(selected,pos):
                z*=f.get(tuple(a[j] for j in ix),0)
                if not z:break
            if z:
                k=a[:vi]+a[vi+1:];new[k]=new.get(k,0)+z
        if not new:return 0
        if out:factors.append((out,new))
        else:constant*=new.get((),0)
        remaining.remove(v)
    return constant
def solve(n,q,cs,joins,order,decompose,backend):
    st=Counter();base=[Table(c,q) for c in cs];jt=[Table(c,q) for c in joins] if 'J' in order else []
    full=(1<<q)-1;degree=[sum(i in c.vs for c in cs) for i in range(n)];cache={}
    def propagate(d,tables):
        while True:
            old=tuple(d)
            if any(not t.filter(d,st) for t in tables):return False
            if tuple(d)==old:return True
    def close(d):
        if not all(t.live(d,st) for t in base):return False
        while True:
            old=tuple(d)
            for op in order:
                if op=='P':
                    if not propagate(d,base):return False
                elif op=='J':
                    if not propagate(d,jt):return False
                elif op=='L':
                    # Failed literal: delete only if ordinary propagation proves failure.
                    for i in range(len(d)):
                        if d[i].bit_count()>1:
                            for v in tuple(bits(d[i])):
                                a=list(d);a[i]=1<<v
                                if not propagate(a,base):d[i]&=~(1<<v)
                            if not d[i]:return False
            if tuple(d)==old:return all(t.live(d,st) for t in base)
    def leaf_backend(d):
        if backend=='V':return ve(n,q,cs,d,st)
        if backend=='D':
            rules=cs+[Constraint((i,),tuple((v,) for v in bits(b))) for i,b in enumerate(d) if b!=full]
            m=MDD(n,q,graph_order(n,rules),cap=500000,apply_cap=5000000);r=m.compile(rules)
            st['dag_nodes']+=len(m.nodes);st['dag_calls']+=m.calls
            w=m.witness(r)
            assert w is None or verify(w,rules,n,q)
            return m.count(r)
        raise AssertionError
    def dfs(d,split=True):
        st['nodes']+=1
        if not close(d):return 0
        k=tuple(d)
        if backend=='M' and k in cache:st['hits']+=1;return cache[k]
        left=[i for i,b in enumerate(d) if b.bit_count()>1]
        if not left:return 1
        if decompose and split:
            parts=components(n,cs,d)
            if len(parts)>1:
                st['splits']+=1;count=1
                for comp in parts:
                    cc=restricted(cs,d,comp)
                    # Domains retained through unary rules, including free vars.
                    cc+=[Constraint((j,),tuple((v,) for v in bits(d[i]))) for j,i in enumerate(comp)]
                    c,ss=solve(len(comp),q,cc,join_rules(cc,q) if 'J' in order else [],order,decompose,backend)
                    count*=c;st.update(ss)
                    if not count:break
                return count
        if backend in ('V','D'):return leaf_backend(d)
        i=min(left,key=lambda i:(d[i].bit_count(),-degree[i],i));total=0
        for v in bits(d[i]):
            cp=list(d);cp[i]=1<<v;total+=dfs(cp)
        if backend=='M':cache[k]=total
        return total
    return dfs([full]*n),dict(st)
def runs(a):return tuple(len(list(g)) for x,g in groupby(a) if x)
def add_cases():
    cases=[]
    def add(f,n,q,cs,expected=None):
        if expected is None:
            # independent exhaustive enumerator, no propagation, joins, memo or diagram.
            expected=sum(verify(a,cs,n,q) for a in product(range(q),repeat=n))
        cases.append((f,n,q,cs,expected))
    for j in range(4):
        n=8;cs=[clause(tuple(R.sample(range(n),3)),tuple(R.randrange(2) for _ in range(3))) for _ in range(13+j)]
        if j==3:cs+=[fixed(0,0,2),fixed(0,1,2)]
        add('SAT',n,2,cs)
    for j in range(4):
        n=7;cs=[neq(a,b,3) for a,b in combinations(range(n),2) if R.random()<.35]
        if j==3:cs+=[neq(a,b,3) for a,b in combinations(range(4),2)]
        add('coloracion',n,3,cs)
        n=9;cs=[one(tuple(R.sample(range(n),3))) for _ in range(4+j)]
        add('cobertura',n,2,cs)
        n=9;cs=[rule(tuple(R.sample(range(n),3)),2,lambda a,b=R.randrange(2):sum(a)%2==b) for _ in range(4+j)]
        add('paridad',n,2,cs)
        w=[R.randrange(1,50) for _ in range(9)];target=sum(w[:j+2]) if j!=3 else sum(w)+1
        add('subconjuntos',9,2,[rule(tuple(range(9)),2,lambda a:sum(x*y for x,y in zip(w,a))==target)])
        n=5;cs=[neq(a,b,n) for a,b in combinations(range(n),2)]
        for i in range(n):
            allow=set(R.sample(range(n),2))|{i};cs.append(rule((i,),n,lambda a:a[0] in allow))
        if j==3:cs+=[fixed(0,0,n),fixed(1,0,n)]
        add('matching',n,n,cs)
        es={e for e in combinations(range(n),2) if R.random()<.55}|{(i,i+1) for i in range(n-1)}
        cs=[neq(a,b,n) for a,b in combinations(range(n),2)]+[rule((i,i+1),n,lambda a:tuple(sorted(a)) in es) for i in range(n-1)]
        if j==3:cs+=[fixed(0,0,n),fixed(n-1,0,n)]
        add('Hamilton',n,n,cs)
    for j in range(3):
        k=4;n=16;grid=[R.randrange(2) for _ in range(n)]
        lines=[tuple(range(i*k,(i+1)*k)) for i in range(k)]+[tuple(range(i,n,k)) for i in range(k)]
        cs=[rule(v,2,lambda a,b=runs(grid[i] for i in v):runs(a)==b) for v in lines]
        if j==2:cs+=[fixed(0,0,2),fixed(0,1,2)]
        add('nonograma',n,2,cs)
    # Sudoku oracle: independent enumeration of permutations of rows.
    for family,k in [('sudoku',4),('latino',3)]:
        n=k*k;p=list(permutations(range(k)));boards=[]
        for rows in product(p,repeat=k):
            if any(len({r[c] for r in rows})!=k for c in range(k)):continue
            if family=='sudoku' and any(len({rows[r+i][c+j] for i in range(2) for j in range(2)})!=4 for r in (0,2) for c in (0,2)):continue
            boards.append(tuple(x for row in rows for x in row))
        units=[list(range(i*k,(i+1)*k)) for i in range(k)]+[list(range(i,n,k)) for i in range(k)]
        if family=='sudoku':units.extend([[k*(r+i)+c+j for i in range(2) for j in range(2)] for r in (0,2) for c in (0,2)])
        assert len(boards)==(288 if family=='sudoku' else 12)
        base=list({neq(a,b,k) for u in units for a,b in combinations(u,2)})
        base.sort(key=lambda c:c.vs)
        for j in range(3):
            b=R.choice(boards);ix=R.sample(range(n),j+2);pins=[fixed(i,b[i],k) for i in ix]
            if j==2:pins.append(fixed(ix[0],(b[ix[0]]+1)%k,k))
            add(family,n,k,base+pins,sum(all(c.check(x) for c in pins) for x in boards))
    for k in (2,3,4):
        cs=[neq(3*i+a,3*i+b,3) for i in range(k) for a,b in combinations(range(3),2)]
        add('componentes',3*k,3,cs,6**k)
    return cases
def main():
    cases=add_cases();orders=[x for k in range(4) for x in permutations('PJL',k)]
    schedules=list(product(orders,(False,True),('S','M','V','D')))
    print('cases',len(cases),'schedules',len(schedules),flush=True)
    out=[]
    for i,(f,n,q,cs,expected) in enumerate(cases):
        t=perf_counter_ns();joins=join_rules(cs,q);pre=elapsed(t)
        row=dict(id=i,family=f,n=n,q=q,expected=expected,join_us=pre,joins=len(joins),runs=[])
        for order,d,b in schedules:
            start=perf_counter_ns()
            result,st=solve(n,q,cs,joins,order,d,b);dt=elapsed(start)
            assert result==expected,(i,f,order,d,b,result,expected)
            row['runs'].append(dict(order=''.join(order),decompose=d,backend=b,count=result,us=dt,**st))
        out.append(row);(HERE/'resultados_csp.json').write_text(json.dumps(out))
        print(i,f,expected,'OK',len(schedules),flush=True)
    print('TOTAL',len(cases)*len(schedules),flush=True)
if __name__=='__main__':main()
