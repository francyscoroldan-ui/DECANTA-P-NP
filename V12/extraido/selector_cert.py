"""Kimi route, corrected: retain a separate independently checkable conflict for each branch."""
ROWS=((1,0,0),(0,1,0),(0,0,1))
def solve(m,pins):
    if m<1:raise ValueError('m')
    by=[[] for _ in range(m)];pins=set(pins)
    for v,b in pins:
        if not 0<=v<3*m or b not in (0,1):raise ValueError('pin')
        by[v//3].append((v,b))
    conflicts={}
    for t in (0,1):
        w=[]
        for i,P in enumerate(by):
            options=[r for r in ROWS if r[0]==t and all(r[v%3]==b for v,b in P)]
            if not options:conflicts[t]=(i,tuple(P));break
            w.extend(options[0])
        else:
            assert check(m,pins,('sat',w));return 'sat',w
    assert check(m,pins,('unsat',conflicts));return 'unsat',conflicts

def check(m,pins,answer):
    pins=set(pins);st,z=answer
    if st=='sat':return len(z)==3*m and all(v in (0,1) for v in z) and all(sum(z[3*i:3*i+3])==1 and z[3*i]==z[0] for i in range(m)) and all(z[v]==b for v,b in pins)
    if st!='unsat' or set(z)!={0,1}:return False
    for t,(i,P) in z.items():
        if not 0<=i<m or any((v,b) not in pins or v//3!=i for v,b in P):return False
        if any(r[0]==t and all(r[v%3]==b for v,b in P) for r in ROWS):return False
    return True
