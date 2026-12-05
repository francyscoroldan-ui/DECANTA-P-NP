import hashlib,json,zipfile
from pathlib import Path
base=Path(__file__).resolve().parent
meta=json.loads((base/'MANIFIESTO_SHA256.json').read_text())
assert len(meta)==16 and len({x['name'] for x in meta})==16
for m in meta:
    p=base/'05_ARCHIVOS_HISTORICOS'/m['name']
    assert p.stat().st_size==m['bytes'], p
    assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'], p
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None and len(z.namelist())==m['entries'],p
        for d in m['documents']:
            assert z.read(d)==(base/'04_INFORMES_ORIGINALES'/p.stem/d.rsplit('/',1)[-1]).read_bytes(),d
    print('OK',p.name)
print('Corte V11 íntegro: 16 archivos originales y todos los documentos copiados.')
