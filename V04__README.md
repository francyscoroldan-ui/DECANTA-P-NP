# DECANTA V4 — coste de resolver frente a verificar

Investigación experimental de la hipótesis de Francisco Roldán: el conocimiento previo y su representación pueden acercar el coste de resolver al de verificar. No demuestra P=NP.

## Reproducción
Python 3.10+, C++17 (GCC), NumPy/SciPy para oráculos independientes. Los kernels principales se invocan en el mismo proceso mediante ctypes. Compilar una vez antes de medir:
```bash
make
OPENBLAS_NUM_THREADS=1 DECANTA_OUTPUT=resultados_v4_cpu.json python benchmark.py
python sudoku_batch.py
./catalogo catalogo17_compilado.txt
python conocimiento.py
OPENBLAS_NUM_THREADS=1 python conocimientos_reutilizables.py
python valida_v4.py
python anteriores.py
python extendidos.py
```
Los datos de experimentos anteriores se incluyen para reproducibilidad, con licencia Tdoku heredada. Las respuestas conocidas solo se usan para verificar. Los índices de conocimiento se preparan explícitamente como experimentos separados. El índice Sudoku se **recalcula** resolviendo y contando hasta dos cada instancia; se compara con las respuestas conocidas, no se alimentan estas al solver. El índice de reglas base solo recibe las restricciones compartidas, no las consultas adicionales. El índice de sumas recibe los pesos, no los futuros objetivos.

## Definición de costes
- `compile_us` y `compile_cpu_us`: reconocer estructura y convertir restricciones a una representación compacta. No se incluye crear el caso de prueba ni generar su oráculo. La compilación inicial de binarios tampoco se carga por problema.
- `kernel_us`: encontrar solución o decidir imposibilidad en la representación preparada. No incluye reconstruir asignaciones auxiliares de circuitos ni convertir la salida a todas las variables originales.
- `warm_us`, `cpu_us`: resolución de nuevo en un plan ya preparado, incluida reconstrucción del testigo original cuando corresponde. No se conserva el resultado de consultas anteriores en el plan de propósito general. Para detectar varianza se mide hasta 5 veces; se usa la mediana. Si un caso supera 100ms o presupuesto, se mide una vez.
- `cold_us`: preparación + primera resolución.
- `verify_us`, `verify_cpu_us`: verificar la respuesta en la misma representación preparada, con la entrada y respuesta residentes; para funciones nativas se repiten llamadas por lotes, excluyendo el coste Python de convertir una respuesta a array. Se verifica además la respuesta contra **todas las restricciones originales**, con `original_verify_us` separado. No se usa un verificador lento como evidencia de igualdad.
- Verificar una respuesta positiva no certifica unicidad ni un conteo total; se distingue decisión, conteo y unicidad. Para resultados negativos, solo se compara tiempo de verificación cuando existe un certificado estructural que puede comprobarse (Hall, separador, clique, contradicción afín, congruencia). Se comprueba respecto de la estructura reconocida; la transformación exacta se valida en la preparación. Para otros UNSAT se valida la clasificación contra el oráculo independiente, pero no se asigna un tiempo de verificación de certificado inexistente.
- `plan_bytes`: estimación del tamaño del plan preparado (no toda la memoria temporal y no las restricciones originales); RSS high-water se mide para todo el proceso/harness, no atribuido a una sola instancia. Límites de tabla MITM de 128 MiB normalmente y 512 MiB en prueba extendida. No se estima precio monetario.
- El presupuesto de 3s es cooperativo para el cálculo, no un límite estricto de tiempo total incluida preparación. `budget` significa sin conclusión.
- Los microbenchmarks repetidos pueden beneficiar cachés de CPU. Los lotes Sudoku e índice de catálogo también prueban consultas distintas, no únicamente repeticiones. Los tiempos de distintas ejecuciones varían.

## Motor
`planner.py` reconoce reglas exactas y selecciona kernels sin etiquetas de familia. Sudoku: máscaras incrementales de candidatos y posiciones, propagación de singles, opción de intersecciones, elección de restricción de menor dominio. CNF: CDCL y búsqueda local de testigo. Grafos: reconocimiento de cadena/permutación, conectividad, separadores y rotaciones de extremos. Asignaciones: bipartito y certificado Hall. Circuitos aritméticos: recuperar pesos y objetivo, congruencias, DP y MITM. Secuencias: autómata y sondeo. Restricciones genéricas pequeñas: propagación por tablas y all-different por matching. GF(2) y casos de conteo general: Python exacto. El motor C++/ctypes es de un solo hilo para esta evaluación.

## Evidencia
- `resultados_v4_cpu.json` (y corrida previa `resultados_v4.json`): 227 ejecuciones principales = 225 problemas + dos controles de conteo. 225/227 = 223/225 principales + dos controles. Se repiten las mismas semillas de V3, 176 originales, 15 estrés, 19 nivel2 y 15 nivel3. Resta suma 50 por presupuesto de memoria estándar y nonograma 50x50 por tiempo. Mediana de kernel/verificación para 168 positivos no-fallback ~109x; tiempo de ejecución completo ~124x, CPU ~123x, coste frío ~4.088x. Los 28 negativos con certificado tienen mediana de kernel/certificado ~1,65x, no es comparable a los negativos sin certificado.
- `resultados_sudoku_native.json`, `resultados_sudoku_batch.json`: 352 ejecuciones (64 de 17 pistas, 32 extremos, 256 de la muestra inicial; pueden solaparse entre muestras). Se confirma solución única. V3 mediana 10,71ms en los 64; V4 kernel ~11us. Verificación optimizada ~0,19us. Se registran decisión y unicidad por separado, y tiempos por lote.
- `resultados_catalogo.json`, `resultados_catalogo_final.json`: 49.158 rompecabezas resueltos de nuevo, validados, índice construido en ~0,71–0,72s. Payload claves+respuestas 5.653.170 bytes (no incluye overhead de hash). Consulta y extracción ~0,276–0,326us, verificación ~0,243–0,245us. En 49.158 permutaciones de dígitos, todos los hits; en 1.000 nuevos intercambios de filas, todos los misses y retorno a solver exacto correcto, ~15us. No son todos los sudokus posibles de 17 pistas.
- `resultados_conocimiento.json`: 102 consultas de V1. Catálogo de todas las soluciones base mediante MDD y máscaras de bits; 74 positivas (50 con relación decisión/verificación <=2), mediana decisión ~1,45x, conteo exacto ~2,64x, con estructuras y entradas ya codificadas. Preparación 0,92–289ms, memoria estimada máx 5,24MB incluyendo copias Python y nativas; mediana de codificar cada consulta ~28us, no incluida en el kernel.
- `resultados_indice_reutilizable.json`: 19 conjuntos de pesos originales intentados; índice exacto reutilizable pudo prepararse en 13 (los otros 6 exceden diseño/límite). 143 consultas (original + 10 nuevas por conjunto), verificadas por oráculo independiente MITM; mediana positiva query/verify 1,12x (109 positivas). DP precompilada o catálogo empaquetado de todas las sumas; tiempo preparación hasta 1,44s y tabla hasta 128 MiB. Cuatro matrices afines, 40 consultas nuevas de RHS, 20 positivas, relación mediana 1,17x, preparación ~0,67–6,91ms y memoria estimada hasta ~4,98 MB. No se usan las respuestas para construir los índices de matrices.
- `resultados_independientes_v1.json`: 24 casos independientes de V1; decisión V4 y verificación cardinalidad truncada a dos con V2.
- `validacion_v4.json`, `validacion_adicional.json`: 1.200 pruebas independientes de V3 repetidas con kernels V4, 300 CSP aleatorios y 100 sudokus con cero/una/múltiples soluciones contrastados con verificador y solucionador independiente. Correctas. Además se repiten las 250 pruebas CSP y 500 matching de regresión V2 y las 100 pruebas MDD de V1.
- `resultado_extendido_suma.json`: suma de 50 se resuelve nuevamente ~14s y se comprueba circuito completo. No se cuenta como éxito de 3s.
- `resultado_extendido_regular.json`: nonograma 50 permanece abierto en 20s de búsqueda. No se declara insoluble.

## Interpretación
El experimento demuestra amortización y reutilización efectiva para familias con conocimiento precompilable de tamaño manejable. No establece igualdad asintótica: los catálogos, DP por rango numérico, MITM, BDD/MDD y CDCL pueden necesitar recursos exponenciales. Los casos generados, muchos plantados o con obstrucciones estructurales, no representan el peor caso. Una demostración de P=NP requeriría garantizar crecimiento polinómico del coste total (incluidos representación y adquisición de conocimiento) para todas las entradas de una familia NP-completa de tamaño arbitrario. Tener tiempos similares en consultas finitas, con trabajo previo pagado, no basta. Tampoco se pretende originalidad de algoritmos de emparejamiento, CDCL, MITM, búsqueda de grafos o compilación de conocimiento.
