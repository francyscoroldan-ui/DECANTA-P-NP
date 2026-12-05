"""New stress cases (not used for choosing the adaptive policy)."""
from prueba import *
R=random.Random(20261205)
K=Knowledge()
results={'seed':20261205,'budget_s':3,'node_cap':200000,'cases':[]}
def run(family,label,n,q,cs,e,oracle):
    v=solve(n,q,cs,1,K,seconds=3)
    if v['status']!='budget':
        assert v['count']==e
        if e:assert verify(v['witness'],cs,n,q)
    results['cases'].append(dict(family=family,label=label,n=n,q=q,constraints=len(cs),expected=e,oracle=oracle,**v))
    print(family,label,v['status'],round(v['ms'],1),v['branches'],flush=True)
for n in (150,200):
    a=[R.randrange(2) for _ in range(n)];cs=[]
    for j in range(round(n*4.25)):
        vs=R.sample(range(n),3);s=[R.randrange(2) for _ in vs]
        if not any(a[v]==x for v,x in zip(vs,s)):s[0]=a[vs[0]]
        cs.append(clause(vs,s))
    run('3-SAT',f'{n}/planted',n,2,cs,1,'planted')
for h in (5,8,10):
    n=h*(h+1);cs=[clause(tuple(i*h+j for j in range(h)),[1]*h) for i in range(h+1)]
    cs += [clause((i*h+j,i*h+k),[0,0]) for i in range(h+1) for j,k in combinations(range(h),2)]
    cs += [clause((i*h+j,k*h+j),[0,0]) for j in range(h) for i,k in combinations(range(h+1),2)]
    run('Palomar SAT',f'{h+1} pigeons/{h} holes',n,2,cs,0,'pigeonhole principle')
for n in (28,36):
    for mode in ('path','cut_vertex'):
        if mode=='path':
            ed={e for i,j in combinations(range(n),2) if R.random()<2.5/n for e in ((i,j),(j,i))}
            p=R.sample(range(n),n)
            ed|={e for i,j in zip(p,p[1:]) for e in ((i,j),(j,i))}
        else:
            # Three nonempty connected lobes meeting at one articulation:
            # a Hamiltonian path cannot visit all three.
            group=[i%3 for i in range(n)]
            ed={e for i,j in combinations(range(1,n),2) if group[i]==group[j] and (j-i==3 or R.random()<.3) for e in ((i,j),(j,i))}
            ed|={e for i in (1,2,3) for e in ((0,i),(i,0))}
        cs=alldiff_edges([list(range(n))],n)+[Constraint((i,i+1),tuple(sorted(ed))) for i in range(n-1)]
        run('Camino hamiltoniano',f'{n}/{mode}',n,n,cs,int(mode=='path'),'planted path or articulation obstruction')
def half_sums(ws):
    ss=[0]
    for w in ws:ss += [s+w for s in ss]
    return ss
for m in (20,24):
    for mode in ('planted','random'):
        ws=[R.randrange(10**7,10**8) for _ in range(m)]
        t=sum(w for w in ws if R.random()<.5) if mode=='planted' else R.randrange(sum(ws)+1)
        left=set(half_sums(ws[:m//2]));right=half_sums(ws[m//2:])
        e=int(any(t-x in left for x in right))
        B=sum(ws).bit_length();n=m
        def alloc():
            global n
            i=n;n+=1;return i
        cs=[];state=[alloc() for j in range(B)];cs.extend(fixed(i,0,2) for i in state)
        for k,w in enumerate(ws):
            carry=alloc();cs.append(fixed(carry,0,2));new=[]
            for j in range(B):
                s=alloc();co=alloc();new.append(s)
                if w&(1<<j):cs.append(rule((state[j],k,carry,s,co),2,lambda a:a[0]+a[1]+a[2]==a[3]+2*a[4]))
                else:cs.append(rule((state[j],carry,s,co),2,lambda a:a[0]+a[1]==a[2]+2*a[3]))
                carry=co
            cs.append(fixed(carry,0,2));state=new
        cs.extend(fixed(i,(t>>j)&1,2) for j,i in enumerate(state))
        run('Suma de subconjuntos',f'{m}/8 digits/{mode}',n,2,cs,e,'meet in the middle')
def row_patterns(k,clue):
    r=len(clue)
    if not r:return ((0,)*k,)
    extra=k-sum(clue)-r+1
    out=[]
    for bars in combinations(range(extra+r),r):
        gaps=[b-a-1 for a,b in zip((-1,)+bars,bars+(extra+r,))]
        row=[0]*gaps[0]
        for j,v in enumerate(clue):row.extend([1]*v);row.extend([0]*(gaps[j+1]+(j<r-1)))
        assert len(row)==k and runs(row)==clue
        out.append(tuple(row))
    return tuple(out)
for k in (20,25):
    w=[int(R.random()<.5) for i in range(k*k)]
    units=[[k*i+j for j in range(k)] for i in range(k)]+[[k*i+j for i in range(k)] for j in range(k)]
    cs=[Constraint(tuple(u),row_patterns(k,runs([w[v] for v in u]))) for u in units]
    run('Nonograma',f'{k}x{k}',k*k,2,cs,1,'planted bitmap')
json.dump(results,open(ROOT/'resultados_estres.json','w'),indent=2)
