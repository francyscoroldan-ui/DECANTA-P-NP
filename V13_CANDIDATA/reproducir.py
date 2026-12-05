from pathlib import Path
import os, subprocess, sys, tempfile, zipfile, hashlib
root=Path(__file__).resolve().parent
p=root/'originales'/'DECANTA_V12_CORTE_COMUN_R02.zip'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='294ea909ede02d5d94f2c55b1fa5fbf65b6737aa50ce9647661a703b6f8bff65'
with tempfile.TemporaryDirectory() as d:
    with zipfile.ZipFile(p) as z: z.extractall(d)
    b=Path(d)
    env=dict(os.environ, PYTHONPATH=os.pathsep.join(str(x) for x in [b,b/'v11',b/'r01']), PYTHONDONTWRITEBYTECODE='1')
    subprocess.run([sys.executable, str(root/'v13'/'validar13.py')],env=env,check=True)
