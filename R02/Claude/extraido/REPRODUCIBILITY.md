# Reproducibilidad — rama R02 (Claude Opus 4.8)

## Entorno
- Python 3.11, biblioteca estándar.
- `sympy` 1.14 (SOLO para la auditoría §4 / SNF: `pip install sympy`).
- Sin punto flotante en los certificados: aritmética exacta `fractions.Fraction`.

## Supuestos de rutas
Los scripts de auditoría importan el corte V12 **extraído** y usan rutas absolutas hacia él.
Para reejecutar, un auditor cruzado debe:
1. Extraer el corte V12 (JSON de 61 archivos) a un directorio `EXTRACTED/` que contenga
   `motor12.py`, `occ.py`, `modular.py`, `validar12.py`, `v8_patch/decanta_v8/`,
   `correcciones_claude/`, y los paquetes `v11/` y `r01/`.
2. Ajustar en cada script la constante de ruta (`EXT = ".../extracted"`, etc.) a su `EXTRACTED/`.
   En la rama tal cual, esa ruta es `/tmp/.../v12work/extracted`.
3. Los scripts de `contrib/` y `bank/` añaden al `sys.path`: `EXTRACTED`, `EXTRACTED/v11`,
   `EXTRACTED/r01`, `EXTRACTED/v8_patch/decanta_v8`, `EXTRACTED/correcciones_claude` y `contrib/`.

El corte V12 original NO se incluye en esta rama (es la fuente auditada, no mi trabajo). Su
hash queda registrado en `INFORME_R02.md §0` y aquí:
- entrega JSON V12: `17d2ed6569edcd140fbb47168e1bb41e0b6dc1bba03139ffeb1f4666ef8cde30`
- ZIP original declarado: `294ea909ede02d5d94f2c55b1fa5fbf65b6737aa50ce9647661a703b6f8bff65`

## Comandos (desde la raíz de los scripts, con las rutas ajustadas)

```bash
# Auditorías independientes (oráculos de fuerza bruta)
python3 -I audits/audit_quotient.py      # §1 biyección + #SAT   (semilla 20261205)
python3 -I audits/audit_horn.py          # §2 Horn renombrable   (semilla 2024)
python3 -I audits/audit_modular.py       # §4 SNF / #sol=q^n/|M| (semilla 404; requiere sympy)
python3 -I audits/audit_occ.py           # §5 OCT con signos     (semilla 5151)
python3 -I audits/audit_v8dup.py         # V8 duplicados vs parche (semilla 8812026)

# Reproducción de la validación propia de V12 (debe salir bit-idéntica salvo tiempos)
#   requiere PYTHONPATH = EXTRACTED:EXTRACTED/v11:EXTRACTED/r01
python3 EXTRACTED/validar12.py

# Contribución: certificado de Farkas
python3 -I contrib/test_soundness.py     # soundness + cobertura (semilla 9001)
python3 -I contrib/php_separation.py     # Thm 2 + separaciones (a)(b)(c)
python3 -I contrib/php_contrast.py       # V12 vs Farkas vs DPLL en palomar
python3 -I contrib/limits.py             # frontera: 3-SAT (semilla 4267)

# Banco adversarial completo (semilla 42673) -> bank/bank_results.json
python3 -I bank/adversarial_bank.py
```

## Resultados esperados (ya guardados en los `logs_*.txt`)
- `audit_quotient`: trials=4000, 0 bugs (bijección + #SAT + engine).
- `audit_horn`: 3000+3000, recognition_ok + decision_ok, 0 bugs.
- `audit_modular`: 3000, 0 bugs; width 1144/1144.
- `audit_occ`: 2500, 0 bugs (2221 existe / 279 None).
- `audit_v8dup`: original 133 wrong + 205 crash / parche 0+0 sobre 1500.
- `test_soundness`: 0 violaciones, 0 fallos de verify, cobertura 802/817.
- `php_separation`: (a) factible 1/n n=2..7; (b) cert verificado n=2..8; (c) K4-Tseitin factible 1/2.
- `php_contrast`: motor12 UNKNOWN en h=6; Farkas verificado para todos.
- `limits`: 40/40 3-SAT con x=1/2 factible (11 UNSAT).
- `adversarial_bank`: 37 filas, 0 discrepancias.

## Verificador portátil mínimo
Para comprobar CUALQUIER certificado sin ejecutar nada más, basta `contrib/farkas.py`:
```python
from fractions import Fraction as F
from farkas import verify_farkas
assert verify_farkas(A, b, y)   # y>=0, yᵀA=0, yᵀb>0  => el sistema Ax>=b es infactible
```
