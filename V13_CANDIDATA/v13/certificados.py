"""V13 candidate: source-linked Farkas certificates and Hall recognition.
CNF signed 1-based literals. Proof is a list of terms (kind, payload, integer weight).
All terms must be implied by original CNF or Boolean box. No SAT claim from absence.
"""
from collections import defaultdict, deque
from itertools import combinations
from fractions import Fraction

def clean(n, clauses):
    if type(n) is not int or n < 0: raise ValueError('n')
    out=[]
    for c in clauses:
        c=tuple(c)
        if any(type(v) is not int or v==0 or abs(v)>n for v in c): raise ValueError('literal')
        out.append(frozenset(c))
    return tuple(out)

def verify(n, clauses, proof):
    """Checks provenance and exact nonnegative sum; rejects malformed certificates.
    Weight is an integer or a pair [numerator, denominator] of integers.
    """
    try:
        cs=clean(n,clauses); neg={c for c in cs if len(c)==2 and all(v<0 for v in c)}
        total=defaultdict(Fraction); rhs=Fraction(0)
        for kind,payload,weight in proof:
            if type(weight) is int: w=Fraction(weight)
            elif isinstance(weight,(tuple,list)) and len(weight)==2 and all(type(t) is int for t in weight): w=Fraction(*weight)
            else: return False
            if w<=0:return False
            if kind=='clause':
                if type(payload) is not int or not 0<=payload<len(cs):return False
                c=cs[payload]; rhs+=w*(1-sum(v<0 for v in c))
                for v in c:total[abs(v)]+=w*(1 if v>0 else -1)
            elif kind=='amo':
                if not isinstance(payload,(tuple,list)) or not payload:return False
                if any(type(v) is not int or not 1<=v<=n for v in payload) or len(set(payload))!=len(payload):return False
                if not all(frozenset((-u,-v)) in neg for u,v in combinations(payload,2)):return False
                rhs-=w
                for v in payload:total[v]-=w
            elif kind in ('lower','upper'):
                if type(payload) is not int or not 1<=payload<=n:return False
                total[payload]+=w if kind=='lower' else -w
                if kind=='upper':rhs-=w
            else:return False
        return rhs>0 and all(x==0 for x in total.values())
    except (TypeError,ValueError,ZeroDivisionError,IndexError,KeyError,OverflowError):return False

def hall_certificate(n, clauses):
    """Greedy disjoint positive demands and greedy disjoint AMO resources.
    Matching finds Hall-deficient subset, then emits a source-linked certificate.
    None = not recognized, not SAT. Deterministic choices for a fixed CNF order.
    """
    cs=clean(n,clauses); demands=[]; used=set()
    for i,c in enumerate(cs):
        if not c:return [('clause',i,1)]
        if all(v>0 for v in c) and not (used & c):
            demands.append(i);used.update(c)
    if not demands:return None
    adj=defaultdict(set)
    for c in cs:
        if len(c)==2 and all(v<0 for v in c):
            a,b=sorted(-v for v in c);adj[a].add(b);adj[b].add(a)
    groups=[]; group={}
    for v in sorted(used,key=lambda v:(-len(adj[v]),v)):
        if v in group:continue
        s=[v]
        for u in sorted(adj[v] & used,key=lambda u:(-len(adj[u]),u)):
            if u not in group and all(u in adj[w] for w in s):s.append(u)
        for u in s:group[u]=len(groups)
        groups.append(tuple(sorted(s)))
    edges={i:tuple(sorted({group[v] for v in cs[i]})) for i in demands}
    match_l={};match_r={}
    for i in demands:
        # BFS alternating path, traversing left->all right, right->matched left.
        q=deque([i]);seen={i};prev={};free=None
        while q and free is None:
            a=q.popleft()
            for r in edges[a]:
                if r in prev:continue
                prev[r]=a
                if r not in match_r:free=r;break
                b=match_r[r]
                if b not in seen:seen.add(b);q.append(b)
        if free is None:
            # All neighbors of reached demands matched into that set; i unmatched.
            S=sorted(seen); T=sorted(prev)
            assert len(S)>len(T)
            cover=set().union(*(cs[j] for j in S))
            proof=[('clause',j,1) for j in S]
            proof += [('amo',groups[r],1) for r in T]
            proof += [('lower',v,1) for r in T for v in groups[r] if v not in cover]
            assert verify(n,cs,proof)
            return proof
        r=free
        while True:
            a=prev[r]; old=match_l.get(a);match_l[a]=r;match_r[r]=a
            if old is None:break
            r=old
    return None
