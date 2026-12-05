# DECANTA V12 — Corte común de segunda ronda

Integración experimental de siete ramas independientes. Fecha: 2026-12-05. No contiene demostración de P=NP ni P≠NP. Mantener V11 congelado. Leer primero `BASE_V12.md`, `AUDITORIA_SIETE.md`, `MISION_R02.md`.

## Qué contiene
- `motor12.py`: sustitución de identidades locales (incluida paridad), reconstrucción, componentes, reconocimiento Horn con renombre, bosque de unión, backdoor fijo y adaptación con presupuesto. La API usa n variables explícitas, ámbitos sin repetición, y filas bitmask como V11. `solve(n,cs,count=True)` devuelve `(status,count,witness,info)`; testigo es un entero con n bits. En modo decisión count no es conteo exacto. UNKNOWN es abstención.
- `modular.py`: compatibilidad, conteo y ancho residual sobre Z_q (SymPy requerido).
- `occ.py`: reconocimiento FPT de corte signado y optimización exacta con presupuesto k.
- `obstrucciones.py`: hipergrafos para operaciones idempotentes generales y cotas inferiores certificables por dual factible.
- `selector_cert.py`: algoritmo especializado EO con certificados independientes de SAT y UNSAT.
- `v11/`, `r01/`, `claude/`: material original extraído, sin cambios. `v8_patch/` y `correcciones_claude/`: copias de código con correcciones puntuales, no sustituyen los originales históricos.
- `validar12.py`, `adicionales.py`, `validar_selector.py`, JSON y logs: pruebas V12. No reejecutan todos los experimentos históricos. No incluyen medición de RSS ni prueba formal de bit-cost de cada implementación. Se contabilizan los nodos del motor y tiempos fríos de los casos grandes.

## Reproducir
Python 3.13.5, SymPy 1.14.0; biblioteca estándar para las otras rutas. Instalar SymPy si no está disponible. Desde este directorio:

```
python validar12.py
python adicionales.py
python validar_selector.py
sha256sum -c MANIFIESTO_SHA256.txt  # antes de reejecutar pruebas, que reescriben JSON y tiempos
```

El manifiesto es integridad del paquete, no prueba de corrección. El informe de Claude y su código se conservan como evidencia original. Las otras cinco entregas externas fueron textuales en la conversación; su registro se incluye, no se dispone de sus archivos crudos completos. El repositorio común V11 permanece https://github.com/francyscoroldan-ui/DECANTA-P-NP en commit 87a9f9db1edf78a0e4696745e9461a13ca91bc07 . V12 no ha sido publicado en ese repositorio. El ZIP integral opcional incluye el paquete maestro V11 original para consultas históricas; el ZIP compacto es suficiente para ejecutar los controles nuevos.
