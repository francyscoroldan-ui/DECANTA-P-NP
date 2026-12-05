#!/usr/bin/env python3
"""
MISION_R02 item 4 — adversarial bank with reliable oracles and cost accounting
(item 2: cold/recognition/transformation/witness/verification/bit-size/total).

Families:
  1. random 3-SAT near ratio 4.267 (new seeds, growing n)      [structured-ish/unstructured]
  2. Tseitin even/odd on bounded-degree (3-regular) graphs      [parity: GF(2) yes, LP no]
  3. pigeonhole PHP_{h+1,h}                                      [LP/Farkas yes, resolution no]
  4. high-width CSP with few identities                         [quotient weak -> search]
  5. small final solution but large construction (EO chains)    [quotient collapses it]
  6. non-Boolean domain CSP (q=3,4) via patched V8              [domain > 2]
  7. deceptive renaming (hidden renamable-Horn)                 [renamed_horn recognizes]
Each: independent oracle decision; V12 motor12 (Boolean) or patched V8 (q-ary);
my Farkas certificate where the family admits one; classification + costs.
Seeds fixed. Raw rows -> bank/bank_results.json.
"""
import sys, json, time, random, itertools, hashlib
EXT="/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted"
CON="/tmp/claude-0/s/816721159810/scratchpad/v12work/contrib"
V8 ="/tmp/claude-0/s/816721159810/scratchpad/v12work/extracted/v8_patch/decanta_v8"
for p in (EXT, CON, V8, EXT+"/correcciones_claude"): sys.path.insert(0,p)
import motor12 as M
from v11 import estructura as e
from fractions import Fraction as F
import farkas, php_separation as PS
import proof_complexity as PC
import hibrido  # patched V8 for q-ary

ROWS=[]; rng=random.Random(42673)

def bits_of_cert(y):
    return sum(v.numerator.bit_length()+v.denominator.bit_length() for v in y)

# ---------- oracles ----------
def brute_sat_cnf(n,cl):
    return any(all(any(((w>>(abs(l)-1))&1)==(l>0) for l in c) for c in cl) for w in range(1<<n))
def cnf_to_rel(n,cl):
    cs=[]
    for c in cl:
        vs=tuple(sorted(abs(l)-1 for l in c)); ix={v:i for i,v in enumerate(vs)}
        good=[]
        for r in range(1<<len(vs)):
            if any(((r>>ix[abs(l)-1])&1)==(l>0) for l in c): good.append(r)
        cs.append((vs,tuple(good)))
    return cs

def run_motor(n,cs,count=False):
    t=time.perf_counter(); st,c,w,info=M.solve(n,cs,count=count,max_nodes=512); dt=time.perf_counter()-t
    vt=None
    if st=='sat' and w is not None:
        t2=time.perf_counter(); ok=e.verify(n,e.normalize(n,cs),w); vt=time.perf_counter()-t2
    return st,c,w,info,dt,vt

def rec(family,n,decided_truth,engine,st,extra):
    # map engine result string to a decision in {sat,unsat,None}
    if st in ('sat','unsat'): decision=st
    elif st=='unsat-cert': decision='unsat'
    elif st.startswith('no-cert'): decision=None   # proven boundary: condicionado
    elif st=='unknown': decision='unknown'
    else: decision='error'
    if decision=='error':
        cls='ERROR'
    elif st.startswith('no-cert'):
        cls='condicionado'
    elif decision=='unknown':
        cls='UNKNOWN'
    elif decided_truth is None:
        cls='experimental'
    else:
        cls='demostrado' if ((decision=='sat')==decided_truth) else 'REFUTADO-ENGINE'
    row=dict(family=family,n=n,engine=engine,result=st,truth=decided_truth,classification=cls,**extra)
    ROWS.append(row)
    flag='' if cls in('demostrado','experimental','UNKNOWN','condicionado') else '  <<< PROBLEM'
    print(f"[{family:26}] n={n:<4} {engine:14} -> {st:22} truth={decided_truth} {cls}{flag}",flush=True)
    return row

# ---------- 1. random 3-SAT ----------
def fam_3sat():
    for n in (12,16,20,24):
        m=round(4.267*n)
        cl=[[ (v if rng.random()<.5 else -v) for v in rng.sample(range(1,n+1),3)] for _ in range(m)]
        truth=brute_sat_cnf(n,cl) if n<=20 else None
        cs=cnf_to_rel(n,cl)
        st,c,w,info,dt,vt=run_motor(n,cs)
        rec("random 3SAT 4.267",n,truth,"motor12",st,
            dict(seconds=round(dt,4),nodes=info['nodes'],routes=dict(info['routes']),witness_verify_s=vt))
        # Farkas provably cannot (width-3): record the proven boundary, not an attempt
        A,b,cl2,cuts=PS.build_amo_lp(n,cl); xh=[F(1,2)]*n
        half=all(sum(A[i][j]*xh[j] for j in range(n))>=b[i] for i in range(len(A)))
        rec("random 3SAT 4.267",n,truth,"farkas",("no-cert(x=1/2 feasible)" if half else "?"),
            dict(note="LP powerless on width-3 (Thm3b)",amo_cliques=len(cl2)))

# ---------- 2. Tseitin 3-regular ----------
def threereg(k,seed):
    # random 3-regular graph on 2k vertices via random perfect matchings
    r=random.Random(seed); V=list(range(2*k)); edges=set()
    for _ in range(3):
        pts=V[:]; r.shuffle(pts); ok=True
        for i in range(0,len(pts),2):
            a,b=pts[i],pts[i+1]
            if a==b or (min(a,b),max(a,b)) in edges: ok=False;break
            edges.add((min(a,b),max(a,b)))
        if not ok: return threereg(k,seed+1000)
    return 2*k,sorted(edges)
def tseitin(nv,edges,charges):
    eid={ed:i+1 for i,ed in enumerate(edges)}; cl=[]
    for v in range(nv):
        inc=[eid[ed] for ed in edges if v in ed]
        for mask in range(1<<len(inc)):
            if (bin(mask).count("1")&1)!=charges[v]:
                cl.append([(-inc[t] if (mask>>t)&1 else inc[t]) for t in range(len(inc))])
    return len(edges),cl
def fam_tseitin():
    for k in (2,3,4):
        nv,edges=threereg(k,k*7)
        for parity_name,chg in (("even",[0]*nv),("odd",[1]+[0]*(nv-1))):
            ne,cl=tseitin(nv,edges,chg)
            truth=brute_sat_cnf(ne,cl) if ne<=22 else None
            cs=cnf_to_rel(ne,cl)
            st,c,w,info,dt,vt=run_motor(ne,cs)
            rec(f"Tseitin 3-reg {parity_name}",ne,truth,"motor12",st,
                dict(seconds=round(dt,4),nodes=info['nodes'],routes=dict(info['routes']),
                     quotient_passes=info.get('quotient_passes'),witness_verify_s=vt))

# ---------- 3. pigeonhole ----------
def fam_php():
    for h in (3,4,5,6):
        m=h+1
        nvars,clauses,_=PS.php_clauses(m,h)
        csrel=cnf_to_rel(nvars,clauses)
        st,c,w,info,dt,vt=run_motor(nvars,csrel)
        rec("pigeonhole PHP",h,False,"motor12",st,
            dict(seconds=round(dt,4),nodes=info['nodes'],routes=dict(info['routes'])))
        A,b,y,cliq=PS.php_certificate(m,h)
        t=time.perf_counter(); ok=farkas.verify_farkas(A,b,y); ct=time.perf_counter()-t
        rec("pigeonhole PHP",h,False,"farkas",("unsat-cert" if ok else "BAD"),
            dict(rows=len(A),verify_s=round(ct,6),cert_bits=bits_of_cert(y),yTb=int(sum(y[i]*b[i] for i in range(len(b))))))

# ---------- 4. high-width CSP, few identities ----------
def fam_highwidth():
    for n in (12,16,20):
        cs=[]
        for _ in range(n//2):
            vs=tuple(rng.sample(range(n),4))
            # random 4-ary relation, ~half rows, scrambled to avoid column identities
            rows=tuple(r for r in range(16) if rng.random()<.5) or (rng.randrange(16),)
            cs.append((vs,rows))
        truth=None
        if n<=20:
            csn=e.normalize(n,cs); truth=any(e.verify(n,csn,w) for w in range(1<<n))
        st,c,w,info,dt,vt=run_motor(n,cs)
        rec("high-width few-identity",n,truth,"motor12",st,
            dict(seconds=round(dt,4),nodes=info['nodes'],routes=dict(info['routes']),
                 removed_variables=info.get('removed_variables'),witness_verify_s=vt))

# ---------- 5. small solution, large construction (EO chain) ----------
def fam_eo():
    # exactly-one over m selectors, chained by equalities -> quotient collapses to 1 class
    for m in (20,50,100):
        n=2*m; cs=[]
        # equalities x_{2i} == x_{2i+1}
        for i in range(m): cs.append(((2*i,2*i+1),(0,3)))
        # exactly-one over the even-indexed representatives
        evens=tuple(2*i for i in range(m))
        rows=tuple(1<<j for j in range(m))  # exactly one hot
        cs.append((evens,rows))
        st,c,w,info,dt,vt=run_motor(n,tuple(cs),count=True)
        rec("EO chain (big build)",n,True,"motor12(count)",st,
            dict(seconds=round(dt,4),count=c,nodes=info['nodes'],
                 removed_variables=info.get('removed_variables'),routes=dict(info['routes'])))

# ---------- 6. non-Boolean (q=3,4) via patched V8 ----------
def fam_nonbool():
    for q in (3,4):
        for n in (2,3,4):
            tabs=[]
            for _ in range(n):
                r=rng.randint(1,2); scope=tuple(rng.sample(range(n),r))
                allrows=list(itertools.product(range(q),repeat=r))
                rows=tuple(tuple(x) for x in rng.sample(allrows,rng.randint(1,len(allrows))))
                tabs.append((scope,rows))
            # brute oracle
            cnt=sum(1 for a in itertools.product(range(q),repeat=n)
                    if all(tuple(a[v] for v in vs) in {tuple(r) for r in rows} for vs,rows in tabs))
            t=time.perf_counter()
            try:
                (c,wsol),info=hibrido.solve(n,q,[(tuple(vs),tuple(tuple(r) for r in rows)) for vs,rows in tabs])
                dt=time.perf_counter()-t; okc=(c==cnt)
                rec(f"non-Boolean q={q}",n,(cnt>0),"V8patch(count)",("sat" if c else "unsat"),
                    dict(seconds=round(dt,5),count=c,brute_count=cnt,count_ok=okc,route=info.get('route')))
            except Exception as ex:
                rec(f"non-Boolean q={q}",n,(cnt>0),"V8patch",f"EXC:{type(ex).__name__}",dict(brute_count=cnt))

# ---------- 7. deceptive renaming (hidden renamable-Horn) ----------
def fam_rename():
    for n in (6,10,14):
        # build a Horn CNF then randomly complement a hidden sign vector s
        s=[rng.randint(0,1) for _ in range(n)]; cl=[]
        for _ in range(2*n):
            k=rng.randint(1,3); vs=rng.sample(range(1,n+1),k)
            # Horn clause: at most one positive literal
            signs=[-1]*k
            if rng.random()<.5: signs[rng.randrange(k)]=1
            c=[signs[t]*vs[t] for t in range(k)]
            # apply hidden renaming s (flip var v if s[v-1])
            c=[(-x if s[abs(x)-1] else x) for x in c]
            cl.append(c)
        truth=brute_sat_cnf(n,cl)
        t=time.perf_counter(); st,w=M.rename_cnf(n,cl); dt=time.perf_counter()-t
        okdec = (st!='unknown') and ((st=='sat')==truth)
        rec("deceptive renaming",n,truth,"rename_cnf",st,
            dict(seconds=round(dt,5),recognized=(st!='unknown'),decision_ok=okdec))

if __name__=="__main__":
    t0=time.perf_counter()
    fam_3sat(); fam_tseitin(); fam_php(); fam_highwidth(); fam_eo(); fam_nonbool(); fam_rename()
    out={"seed":42673,"rows":ROWS,"wall_seconds":round(time.perf_counter()-t0,2)}
    open("/tmp/claude-0/s/816721159810/scratchpad/v12work/bank/bank_results.json","w").write(json.dumps(out,indent=1,default=str))
    disc=[r for r in ROWS if r['classification'] in ('ERROR','REFUTADO-ENGINE')]
    print(f"\nTOTAL rows={len(ROWS)}  discrepancies={len(disc)}  wall={out['wall_seconds']}s")
    for d in disc: print("  DISCREPANCY:",d)
