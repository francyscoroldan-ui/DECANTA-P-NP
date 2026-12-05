import universal as u,runpy,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def capture(n,q,cs,limit=1,knowledge=None,seconds=3):
    if cs and isinstance(cs[0],u.RunConstraint) and n in (1600,2500):
        json.dump([n,[(c.vs,c.clue) for c in cs]],open(ROOT/f'caso_regular_{n}.json','w'))
    if q==2 and len(cs)>1000 and not isinstance(cs[0],(u.Clause,u.RunConstraint)):
        a=u.recover_sum(n,cs)
        if a and len(a[0])==50:json.dump([a[0],a[1]],open(ROOT/'caso_suma_50.json','w'))
    return dict(status='budget',count=None,witness=None,method='capture',ms=0,detail={})
u.solve=capture
os.environ['DECANTA_N3_OUTPUT']='captura_no_es_benchmark.json'
runpy.run_path(str(ROOT/'nivel3.py'),run_name='__main__')
