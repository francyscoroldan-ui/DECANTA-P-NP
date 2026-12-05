from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
mapping=json.loads((root/'RUTAS_ORIGINALES.json').read_text())
out=root/'reconstruido'
for rel,m in mapping.items():
    source=root/m['archivo']
    b=source.read_bytes()
    assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'], rel
    p=out/rel
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(b)
print(f'{len(mapping)} archivos reconstruidos y verificados.')
