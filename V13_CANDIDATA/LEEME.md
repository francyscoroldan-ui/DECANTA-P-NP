# DECANTA V13 · CANDIDATA (no es un corte final)

**Estado: candidata, pendiente de auditoría cruzada independiente.** No se congela como V13 final.

Contenido, sin cambios respecto del traspaso:
- `v13/`: base, motor, certificados, dependencias, validador y logs;
- `reproducir.py`;
- el manifiesto del traspaso, `MANIFIESTO_SHA256.txt`. Cubre también archivos que aquí están en `../V12/` y `../R02/`.

**Reproducción (Claude, 05-12-2026):** `python3 reproducir.py` → **PASS**. El log está en `reproduccion_claude_2026-12-05.log`.
- Es sólo una reproducción de los controles existentes.
- **No** es la auditoría pedida en el encargo: falsos UNSAT, certificados manipulados, Hall, coste en bits, etc. Queda **pendiente**.
- El trabajo de producto GENIO tiene prioridad y la investigación matemática queda archivada.

**No** se reclama una prueba de P=NP ni de P≠NP. Las permutaciones son un módulo separado: no se atribuye a V13 una integración total.
