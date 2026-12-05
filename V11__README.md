# DECANTA V11

Investigación de mecanismos estructurales para SAT/CSP y optimización exacta.
No se afirma haber resuelto P vs NP. No hay dependencias de terceros.

- MAPA_PROBLEMAS.md: 64 casos/variantes, mecanismos, contrastes y direcciones.
- BASE_UNIFICADA.md: lemas, pruebas, resultados y bibliografía.
- estructura.py: solver exacto parcial para relaciones booleanas explícitas.
- energia.py: cambio de coordenadas, cortes de vértices y flujo/corte certificado.
- validar.py: validación exhaustiva y aleatoria contra oráculos independientes.
- escala.py: pruebas sintéticas booleanas y de energía.
- limites.py: controles de falsación que devuelven UNKNOWN.
- resultados_*.json y *.log: resultados de las ejecuciones de esta versión.

Para reproducir en Python 3.10+ desde esta carpeta:

    python validar.py
    python escala.py
    python limites.py

Las pruebas sobrescriben sus respectivos JSON. Semillas fijas; los tiempos varían. Los módulos no son solvers universales: UNKNOWN es un resultado deliberado. Ver BASE_UNIFICADA.md para detalles de representación, objetivos y complejidad.
