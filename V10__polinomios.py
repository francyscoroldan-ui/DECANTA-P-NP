"""Exact Boolean ring operations, sparse ANF and bounded proof derivation.
Monomials are masks of variables; polynomial = frozenset of monomials.
x^2=x, addition is symmetric difference. No training or floating point.
"""
from itertools import product
from functools import lru_cache
from residual import bitids,Budget,Contradiction
from time import perf_counter
ZERO=frozenset()
ONE=frozenset((0,))
def P(*terms):return frozenset(terms)
def var(v):return P(1<<v)
def deg(p):return max((m.bit_count() for m in p),default=-1)
def support(p):
    s=0
    for m in p:s|=m
    return s
def evalp(p,bits):return sum((m&bits)==m for m in p)&1
def mul(p,q):
    s=set()
    for a in p:
        for b in q:
            c=a|b
            if c in s:s.remove(c)
            else:s.add(c)
    return frozenset(s)
def mulmon(p,a):
    s=set()
    for m in p:
        z=m|a
        if z in s:s.remove(z)
        else:s.add(z)
    return frozenset(s)
def split(p,v):
    b=1<<v
    return frozenset(m^b for m in p if m&b),frozenset(m for m in p if not m&b)
def condition(p,v,x):
    a,b=split(p,v);return (a^b) if x else b
def substitute(p,v,f):
    a,b=split(p,v);return b^mul(a,f)
def project_one(eqs,v):
    """Exact existential projection; output equations; weight is variable in general.
    p_i=A_i*x+B_i. Conditions enforce each equation has a root and roots agree.
    """
    parts=[split(p,v) for p in eqs]
    out=[mul(b,ONE^a) for a,b in parts]
    for i,(a,b) in enumerate(parts):
        for c,d in parts[:i]:out.append(mul(a,d)^mul(c,b))
    return tuple(sorted(set(out)-{ZERO},key=lambda p:tuple(sorted(p))))
@lru_cache(maxsize=4096)
def table_anf(vs,rows):
    """Möbius transform of the violation function (0 on permitted assignments)."""
    k=len(vs);flags=[1]*(1<<k)
    for row in rows:flags[sum(x<<i for i,x in enumerate(row))]=0
    for i in range(k):
        for j in range(1<<k):
            if j>>i&1:flags[j]^=flags[j^(1<<i)]
    return frozenset(sum(1<<vs[j] for j in bitids(i)) for i,a in enumerate(flags) if a)
def from_system(tables,xors):
    return tuple([table_anf(tuple(v),tuple(rows)) for v,rows in tables]+[frozenset([1<<i for i in bitids(m)]+([0] if b else [])) for m,b in xors])

def lead(p):return max(p,key=lambda m:(m.bit_count(),m))
def linear_basis(eqs,cap=200000):
    """Row-space basis. Exactly equivalent conjunction; bounded by cap on terms."""
    basis={};work=0
    for p in eqs:
        while p:
            if p==ONE:raise Contradiction
            h=lead(p)
            if h not in basis:basis[h]=p;break
            p=p^basis[h];work+=len(p)
            if work>cap:return tuple(dict.fromkeys(eqs)),False
    return tuple(basis.values()),True

def lift(eqs,variables,d=3,cap=10000):
    """One bounded degree monomial-multiple round, with replayable provenance.
    Not a complete bounded-degree Polynomial Calculus closure.
    All original rows retained, plus consequences; contradictions sound.
    """
    eqs=tuple(p for p in eqs if p);rows=[(p,i,0) for i,p in enumerate(eqs)]
    for i,p in enumerate(eqs):
        if len(rows)>=cap:break
        if deg(p)>d:continue
        for v in variables:
            if len(rows)>=cap:break
            q=mulmon(p,1<<v)
            if q and deg(q)<=d:rows.append((q,i,1<<v))
    basis={};proof=None;stats=dict(rows=len(rows),rank=0,linear=0)
    for j,(p,ix,m) in enumerate(rows):
        trace=1<<j
        while p:
            if p==ONE:
                proof=[(rows[k][1],rows[k][2]) for k in bitids(trace)]
                replay=ZERO
                for i,a in proof:replay^=mulmon(eqs[i],a)
                assert replay==ONE
                return (),proof,stats
            h=lead(p)
            if h not in basis:basis[h]=(p,trace);break
            q,w=basis[h];p^=q;trace^=w
    linear=[(p,[(rows[k][1],rows[k][2]) for k in bitids(w)]) for p,w in basis.values() if deg(p)<=1]
    stats.update(rank=len(basis),linear=len(linear))
    # Store only affine consequences; the rest need not bloat the exact residual.
    for p,pr in linear:
        replay=ZERO
        for i,a in pr:replay^=mulmon(eqs[i],a)
        assert p==replay
    return tuple(p for p,w in linear),None,stats

def normalize(eqs):
    eqs=tuple(sorted(set(eqs)-{ZERO},key=lambda p:(len(p),tuple(sorted(p)))))
    if ONE in eqs:raise Contradiction
    return eqs

def eliminate(n,eqs,deadline,term_cap=2500,degree_cap=12,max_lift_rows=4000,enable_lift=True,batch=True):
    """Reversible functional elimination. Each variable has unique extension.
    Reject expansions above explicit caps; retain equations exactly.
    """
    eqs=normalize(eqs);active=set(range(n));defs=[];st={'removed':0,'initial_eqs':len(eqs),'initial_terms':sum(map(len,eqs)),'max_terms':sum(map(len,eqs)),'lift_rounds':0,'lift_linear':0,'xor_basis_rounds':0,'functional_rounds':0};last_lift=None
    while eqs:
        if perf_counter()>deadline:raise Budget('algebra preparation')
        # Sparse incidence. Candidate score is a provable upper bound on expansion work.
        inc={};cands=[]
        for i,p in enumerate(eqs):
            for v in bitids(support(p)):inc.setdefault(v,[]).append(i)
            for m in p:
                if m and m.bit_count()==1:
                    v=m.bit_length()-1
                    if sum(bool(t&m) for t in p)==1:cands.append((v,i,p^P(m)))
        scored=[]
        for v,i,f in cands:
            work=0;maxbound=0
            for j in inc[v]:
                if j==i:continue
                a,b=split(eqs[j],v);z=len(a)*len(f)+len(b);work+=len(a)*len(f);maxbound=max(maxbound,z)
            if maxbound<=term_cap:scored.append((0 if not f or f==ONE else 1,work,len(f),len(inc[v]),v,i,f))
        # Select transformations with pairwise disjoint equation incidence.
        # They commute, and no selected definition refers to another removed variable.
        touched=set();replacement={};removed_rows=set();chosen=[]
        for _,work,_,_,v,i,f in sorted(scored,key=lambda a:a[:6]):
            if touched.intersection(inc[v]):continue
            updates={};ok=True
            for j in inc[v]:
                if j==i:continue
                p=substitute(eqs[j],v,f)
                if len(p)>term_cap or deg(p)>degree_cap:ok=False;break
                updates[j]=p
            if not ok:continue
            replacement.update(updates);removed_rows.add(i);touched.update(inc[v]);chosen.append((v,f))
            if not batch:break
        if chosen:
            eqs=normalize(replacement.get(j,p) for j,p in enumerate(eqs) if j not in removed_rows)
            for v,f in chosen:active.remove(v);defs.append((v,f))
            st['removed']+=len(chosen);st['functional_rounds']+=1
            st['max_terms']=max(st['max_terms'],sum(map(len,eqs)))
            continue
        # A block of disjoint monomials has an exact distribution with two outputs.
        # Do not pay for lifting when that structural certificate is already available.
        seen=0;disjoint=True
        for m in {m for p in eqs for m in p if m}:
            if seen&m:disjoint=False;break
            seen|=m
        if disjoint:
            st['disjoint_certificate']=True
            break
        # Linear algebra over monomials, not over original variables.
        b,done=linear_basis(eqs);st['xor_basis_rounds']+=1
        b=normalize(b)
        if done and b!=eqs:
            # Accept only if it unlocks a functional variable or shrinks equation count.
            def fun(p):
                return any(m and m.bit_count()==1 and sum(bool(x&m) for x in p)==1 for m in p)
            if len(b)<len(eqs) or (any(fun(p) for p in b) and not any(fun(p) for p in eqs)):
                eqs=b;continue
        if enable_lift and last_lift!=eqs and len(active)*len(eqs)<=max_lift_rows and len(eqs)<=max_lift_rows:
            last_lift=eqs
            more,proof,stats=lift(eqs,sorted(active),d=3,cap=max_lift_rows)
            st['lift_rounds']+=1;st['lift_linear']+=len(more)
            if proof is not None:raise Contradiction
            b=normalize(eqs+more)
            if b!=eqs:eqs=b;continue
        break
    st.update(residual_vars=len(active),residual_eqs=len(eqs),residual_terms=sum(map(len,eqs)),residual_degree=max(map(deg,eqs),default=0))
    return active,eqs,defs,st

def rebuild(bits,defs):
    for v,p in reversed(defs):
        if evalp(p,bits):bits|=1<<v
        else:bits&=~(1<<v)
    return bits
