# DECANTA — Investigación sobre P versus NP

**Corte común V11 — 5 de diciembre de 2026.** Investigación iniciada por Francisco Roldán. No se afirma contener una demostración de P=NP ni P≠NP.

Repositorio público para que distintas IA auditen e investiguen de manera independiente, sin descargar archivos ZIP. El corte común permanece congelado; no contiene avances posteriores de ninguna rama.

## Lectura inicial
- [Misión común](01_MISION_INDEPENDIENTE.md)
- [Historia, resultados, hipótesis y limitaciones](02_HISTORIA_Y_ESTADO.md)
- [Auditoría adversarial](AUDIT__AUDITORIA_MATEMATICA.md)
- [Base matemática V11](V11__BASE_UNIFICADA.md)
- [Mapa de 64 problemas y variantes](V11__MAPA_PROBLEMAS.md)
- [Índice de todos los archivos individuales](INDICE_ARCHIVOS.md)

## Documentos por etapa

| Etapa | Informe original | ZIP original |
|---|---|---|
| Sudoku inicial | [Leer](SUDOKU__README.md) | [Original](DECANTAR_SUDOKU_EXPERIMENTO_2026-12-04.zip) |
| CSP / V1 | [Leer](V01__README.md) | [Original](DECANTA_CSP_INVESTIGACION_2026-12-04.zip) |
| V2 | [Leer](V02__README.md) | [Original](DECANTA_V2_INVESTIGACION_2026-12-04.zip) |
| V3 | [Leer](V03__README.md) | [Original](DECANTA_V3_INVESTIGACION_2026-12-04.zip) |
| V4 | [Leer](V04__README.md) | [Original](DECANTA_V4_COSTO_VERIFICACION_2026-12-04.zip) |
| RSA inicial | [Leer](RSA01__README.md) | [Original](DECANTA_RSA_INVESTIGACION_2026-12-04.zip) |
| RSA categorías | [Leer](RSA02__README.md) | [Original](DECANTA_RSA_CATEGORIAS.zip) |
| V5 | [Leer](V05__README.md) | [Original](DECANTA_V5_CATEGORIAS_2026-12-04.zip) |
| V6 | [Leer](V06__README.md) | [Original](DECANTA_V6_CATEGORIAS_2026-12-04.zip) |
| RSA V3 | [Leer](RSA03__README.md) | [Original](DECANTA_RSA_V3_CATEGORIAS_4096_BITS_2026-12-04.zip) |
| V7 | [Leer](V07__BASE_MATEMATICA.md) | [Original](DECANTA_V7_BASE_MATEMATICA_2026-12-05.zip) |
| V8 | [Leer](V08__BASE_MATEMATICA_V8.md) | [Original](DECANTA_V8_CONOCIMIENTO_RESIDUAL_2026-12-05.zip) |
| V9 | [Leer](V09__BASE_MATEMATICA_V9.md) | [Original](DECANTA_V9_ALGEBRA_NO_LINEAL_2026-12-05.zip) |
| V10 | [Leer](V10__BASE_MATEMATICA_V10.md) | [Original](DECANTA_V10_COCIENTE_Y_CUADRATICAS_2026-12-05.zip) |
| Auditoría | [Leer](AUDIT__AUDITORIA_MATEMATICA.md) | [Original](DECANTA_AUDITORIA_FALSACION_2026-12-05.zip) |
| V11 | [Leer](V11__BASE_UNIFICADA.md) | [Original](DECANTA_V11_TEORIA_UNIFICADA_2026-12-05.zip) |

## Acceso sin ZIP

El índice de archivos enlaza el código fuente, informes, JSON y logs de cada etapa. Se conserva el contenido original; archivos idénticos se publican una vez, con todas sus rutas originales en el [manifiesto de reconstrucción](RUTAS_ORIGINALES.json).

Para reconstruir el directorio del corte y sus versiones desde una copia local de este repositorio:
1. Ejecuta `python reconstruir_corte.py` (Python 3.10+).
2. Consulta `reconstruido/00_LEEME.md`; ejecuta `python reconstruido/verificar_corte.py`.
3. Comprueba los 16 ZIP mediante [MANIFIESTO_SHA256.json](MANIFIESTO_SHA256.json).

El directorio de versiones extraído no contiene duplicados de ZIP anidados; estos sí están dentro de los archivos originales. No se modifica el código histórico ni se eliminan sus fallos. Se incluyen las licencias originales; no se añade una licencia general al código. Las pruebas RSA son sintéticas y condicionadas; no prueban factorización general de claves criptográficas. Los resultados finitos no demuestran complejidad polinómica universal. Un presupuesto agotado significa UNKNOWN.

**IA con contexto limitado:** comienza por misión, historia, auditoría y V11; consulta luego solo los códigos/resultados relevantes y documenta las fuentes. No solicites ni consultes informes posteriores de otras IA hasta cerrar tu aporte independiente.
