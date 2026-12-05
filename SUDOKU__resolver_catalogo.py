"""Consulta interactiva: ejecuta python resolver_catalogo.py.
Opcional: python resolver_catalogo.py PUZZLE
Precompila el índice al arrancar. Después, cada consulta usa solo reconocimiento,
transformación y validación. No recurre a búsqueda para casos desconocidos.
"""
from pathlib import Path
from catalogo import Catalog
from decantar import parse,verify
import sys,time
path=Path(__file__).with_name('catalogo17_compilado.txt')
start=time.perf_counter()
def records():
    for line in path.open():
        p,s,n=line.split()
        assert n=='1'
        yield parse(p),parse(s)
c=Catalog(records())
print(f'Índice preparado: {len(c.index)} firmas en {time.perf_counter()-start:.2f} s.')
def query(raw):
    try:p=parse(raw)
    except ValueError as e:print(e);return
    if sum(x!=0 for x in p)!=17:
        print('Este índice solo reconoce sudokus de 17 pistas.');return
    t=time.perf_counter_ns(); s=c.query(p); ms=(time.perf_counter_ns()-t)/1e6
    if s is None:print('No reconocido; no se ha demostrado que no tenga solución.');return
    assert verify(p,s)
    print('\n'.join(' '.join(map(str,s[i:i+9])) for i in range(0,81,9)))
    print(f'Solución válida recuperada en {ms:.3f} ms.')
if len(sys.argv)>1:query(sys.argv[1])
else:
    while True:
        try:raw=input('Sudoku (81 caracteres, 0 o punto = vacío; Enter para salir): ')
        except EOFError:break
        if not raw.strip():break
        query(raw)
