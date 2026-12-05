from native_tests import *
L=C.CDLL(str(ROOT/'libsudoku6.so'));S6=L.sudoku6;S6.argtypes=[P,I,P,LL,I];S6.restype=I
rows=[]
data=json.load(open(ROOT/'sudokus.json'));data['muestra_original']=json.load(open(ROOT/'sudoku_original.json'))
for family,ds in data.items():
 for i,z in enumerate(ds):
  g=arr(-1 if c in '.0' else int(c)-1 for c in z['puzzle']);a=(I*81)();st=(C.c_longlong*2)()
  d,dc,ans=native_time(lambda k:S6(g,2,a,st,k),7)
  assert ans==1 and ''.join(str(j+1) for j in a)==z['solution'],(family,i,ans)
  v,vc,chk=native_time(lambda r:SVER(g,a,r),2000);assert chk==2000
  r=dict(family=family,id=i,us=d,cpu_us=dc,verify_us=v,ratio=d/v,nodes=st[0],branches=st[1])
  if family!='muestra_original':
   d5,_,ans5=bench(lambda:SUD(g,2,a,st),rep=3);assert ans5==1
   r.update(v5_us=d5,improvement=d5/d)
  rows.append(r)
 print(family,len(ds),'all unique verified',flush=True)
(ROOT/'resultados_sudoku6.json').write_text(json.dumps(rows,indent=2))
