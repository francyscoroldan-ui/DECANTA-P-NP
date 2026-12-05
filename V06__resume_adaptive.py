from test_adaptive6 import *
# Resume groups from the saved output, reconstruct generators deterministically.
path=ROOT/'resultados_adaptive6.json'
rows=json.load(open(path));skip={(r['family'],r['n'],r['stage']) for r in rows}
def save(f,n,q,b,e,ref,o,stage):
    if (f,n,stage) in skip:return
    r=test(f,n,q,b,e,ref,o,stage);rows.append(r);path.write_text(json.dumps(rows,indent=2));print(stage,f,n,r['status'],r.get('nodes'),len(r['queries']),flush=True)
for f,n,q,b,e,ref,o in old_groups():save(f,n,q,b,e,ref,o,'regression')
for fn,sizes in [(latin,(3,4)),(nonogram,(4,6,8)),(hamilton,(6,8,10)),(match,(6,10)),(parity,(6,12)),(triangle,(8,20))]:
    for k in sizes:save(*fn(k),'regression')
for f,fn,q,sizes in [('3-SAT',old.sat_base,2,(30,36,42)),('coloracion_3',old.color_base,3,(20,28,40)),('cobertura_exacta',old.cover_base,2,(30,42,60))]:
    for n in sizes:
        b,e=fn(n);save(f,n,q,b,e,None,None,'harder')
for fn,sizes in [(latin,(5,)),(nonogram,(10,12,14)),(hamilton,(12,)),(match,(12,16)),(parity,(24,40)),(triangle,(50,100))]:
    for k in sizes:save(*fn(k),'harder')
