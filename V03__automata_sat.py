"""Experimental alternative: exact automata-to-CNF plus system Z3 SAT backend.
No oracle assignment used. Z3 is an external (MIT-licensed) dependency,
loaded via its public C API; optional experiment, not the built-in engine."""
import ctypes as C,ctypes.util,json,time,re,sys,math
from pathlib import Path
from universal import RunConstraint,verify_fast
ROOT=Path(__file__).parent
def encode(n,cs):
    # Keep only automaton states that are forward and backward reachable.
    clauses=[];nv=n
    def alloc():
        nonlocal nv
        nv+=1;return nv
    for vs,clue in cs:
        k=len(vs);zero={};one={};s=0
        for length in clue:
            zero[s]=s
            for j in range(length):one[s]=s+1;s+=1
            zero[s]=s+1;s+=1
        zero[s]=s;acc={s,s-1} if clue else {s};trans=(zero,one)
        forward=[{0}]
        for i in range(k):forward.append({t[v] for v in forward[-1] for t in trans if v in t})
        back=[set() for _ in range(k+1)];back[k]=acc
        for i in range(k-1,-1,-1):back[i]={v for v in forward[i] if any(t.get(v) in back[i+1] for t in trans)}
        layers=[{v:alloc() for v in sorted(forward[i]&back[i])} for i in range(k+1)]
        for layer in layers:
            zs=list(layer.values());clauses.append(zs)
            # Sequential at-most-one constraint, linear in layer width.
            if len(zs)>1:
                aux=[alloc() for _ in range(len(zs)-1)]
                clauses.append([-zs[0],aux[0]])
                for j in range(1,len(zs)-1):
                    clauses.extend(([-zs[j],aux[j]],[-aux[j-1],aux[j]],[-zs[j],-aux[j-1]]))
                clauses.append([-zs[-1],-aux[-1]])
        for i,v in enumerate(vs):
            x=v+1
            for u,z in layers[i].items():
                for b,t in enumerate(trans):
                    w=layers[i+1].get(t.get(u));c=[-z,x if b==0 else -x]
                    clauses.append(c+[w] if w else c)
            for w,z in layers[i+1].items():
                for b,t in enumerate(trans):
                    parents=[p for u,p in layers[i].items() if t.get(u)==w]
                    clauses.append([-z,x if b==0 else -x]+parents)
    return nv,clauses

def z3solve(n,clauses,ms):
    lib=C.CDLL(ctypes.util.find_library('z3') or 'libz3.so.4')
    P=C.c_void_p;S=C.c_char_p;I=C.c_int
    def bind(name,ret,args):
        f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
    conf=bind('Z3_mk_config',P,[])()
    bind('Z3_set_param_value',None,[P,S,S])(conf,b'timeout',str(ms).encode())
    ctx=bind('Z3_mk_context',P,[P])(conf);bind('Z3_del_config',None,[P])(conf)
    sym=bind('Z3_mk_string_symbol',P,[P,S])(ctx,b'QF_BV')
    sol=bind('Z3_mk_solver_for_logic',P,[P,P])(ctx,sym)
    bind('Z3_solver_inc_ref',None,[P,P])(ctx,sol)
    try:
        txt='\n'.join(f'(declare-fun x{i} () Bool)' for i in range(1,n+1))+'\n'
        def lit(x):return f'x{x}' if x>0 else f'(not x{-x})'
        txt+='\n'.join('(assert (or '+' '.join(map(lit,c))+'))' if c else '(assert false)' for c in clauses)
        bind('Z3_solver_from_string',None,[P,P,S])(ctx,sol,txt.encode())
        t=time.perf_counter();status=bind('Z3_solver_check',I,[P,P])(ctx,sol)
        if status==1:
            model=bind('Z3_solver_get_model',P,[P,P])(ctx,sol)
            m=bind('Z3_model_to_string',S,[P,P])(ctx,model).decode()
            # C API model pretty printer uses "x1 -> true".
            pairs={int(i):int(v=='true') for i,v in re.findall(r'x(\d+)\s*->\s*(true|false)',m)}
            if not pairs:
                pairs={int(i):int(v=='true') for i,v in re.findall(r'define-fun x(\d+) \(\) Bool\s+(true|false)',m)}
            return status,[pairs.get(i,0) for i in range(1,n+1)],(time.perf_counter()-t)*1000
        return status,None,(time.perf_counter()-t)*1000
    finally:
        bind('Z3_solver_dec_ref',None,[P,P])(ctx,sol)
        bind('Z3_del_context',None,[P])(ctx)

if __name__=='__main__':
    n,cs=json.load(open(ROOT/'caso_regular_2500.json'));r=[RunConstraint(tuple(v),tuple(c)) for v,c in cs]
    t=time.perf_counter();nv,clauses=encode(n,cs);print('encoding',nv,len(clauses),flush=True)
    st,a,ms=z3solve(nv,clauses,20000)
    w=a[:n] if a else None
    if w:assert verify_fast(w,r,n,2)
    assert st!=-1
    out=dict(status=st,ms=(time.perf_counter()-t)*1000,z3_solve_ms=ms,variables=nv,clauses=len(clauses),witness=w,budget_ms=20000)
    json.dump(out,open(ROOT/'resultado_automata_sat.json','w'),indent=2);print({k:v for k,v in out.items() if k!='witness'},flush=True)
