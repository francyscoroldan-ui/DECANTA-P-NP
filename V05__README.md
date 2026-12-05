# DECANTA V5 — experimentos de categorías (4 de diciembre de 2026, Chile)

Continuación del proyecto de Francisco Roldán. Hipótesis: representar grupos de soluciones por sus reglas y equivalencias, en lugar de guardar cada respuesta, puede reducir recursos y acercar resolución a verificación. Se estudian métodos conocidos de diagramas de decisión (Bryant), cobertura exacta (Knuth), autómatas y programación dinámica, y una variante de meet-in-middle por categorías modulares. No se afirma descubrimiento matemático inédito ni P=NP.

## Reproducción
Python 3.12; C++17, GCC. En el directorio extraído:
```bash
g++ -O3 -std=c++17 -shared -fPIC native_categories.cpp -o libcategories.so
g++ -O3 -std=c++17 subset_categories.cpp -o subset_categories
g++ -O3 -std=c++17 mitm_ext.cpp -o mitm_ext
g++ -O3 -std=c++17 nonogram_categories.cpp -o nonogram_categories
python categorias.py
python native_tests.py
python stress.py
python extended.py
```
Las fuentes heredadas decanta.py, generador_v1.py, mitm_ext.cpp y datos se recuperaron de V4. Licencia Tdoku incluida. El código no depende de una red ni de modelos IA externos.

## Protocolo
1. Se repiten exactamente las consultas (102) de V1/V4 para Sudoku 4x4, SAT, coloreo y cobertura exacta. El modelo base se compila sin conocer futuras restricciones ni respuestas, conserva nodos alcanzables y fusiona subgrafos equivalentes; no enumera completamente las soluciones. En Python se consulta creando una superposición temporal, sin conservar resultados de consultas previas, y se compara el conteo exacto con los resultados independientes históricos.
2. Se amplía a 14 grupos de cuadrados latinos, nonogramas, caminos hamiltonianos, asignaciones, paridad y controles de componentes (140 consultas), con generación nueva de tamaños manejables. La comparación independiente usa propagación/DFS de referencia, truncada a 2 soluciones. Se verifica cada testigo. Estos casos no son una repetición completa de los 225 problemas V4; no se afirma haber superado todos los tamaños anteriores.
3. 400 consultas de suma de subconjuntos (20, 50, 100 y 250 elementos de peso 1–99) sobre categorías de sumas alcanzables de sufijos representadas por bitsets. Se comparan con programación dinámica independiente por conjuntos. 2^n representa todos los subconjuntos, no las soluciones de un objetivo particular. El método depende del rango numérico, por lo que no escala a pesos arbitrariamente grandes.
4. Se repiten las 242 consultas de diagramas en C++ con navegación directa, filtrando las reglas nuevas por máscaras de compatibilidad y memorizando categorías descartadas solo dentro de cada consulta. Todas coinciden con la ejecución Python. Medición de consulta sobre conocimiento y restricción ya codificados; reconstruye testigo, no cuenta todas las soluciones. La preparación del índice y de la consulta se registran por separado. La medición nativa amortiza la construcción de las estructuras de navegación en 30 repeticiones y limpia la caché de descartes en cada una; no equivale a costo frío. El verificador nativo independiente verifica todas las reglas base y extra. Los ratios positivos son medianas por consulta (no razón de medianas). No se compara la prueba de imposibilidad contra la verificación de testigo.
5. 96 sudokus 9x9 históricos: 64 de 17 pistas y 32 extremos. Se usa cobertura exacta mediante categorías de posiciones y dígitos, DLX, sin catálogo de tableros. Se cuenta hasta 2 y se comprueba unicidad y coincidencia de solución. Tiempo incluye construir la estructura por tablero. Es más lento que el solucionador nativo especializado V4. Verificar una cuadrícula no equivale a demostrar unicidad.
6. Se añaden 200 pequeños controles de fuerza bruta y 10 consultas del control de 50 triángulos independientes (6^50 soluciones representadas con 352 nodos). Todos correctos.
7. Se repite el caso difícil V4 de 50 pesos de 15 dígitos. Cuatro bloques de sumas parciales se organizan por residuo mod 256; solo se combinan los residuos compatibles con el objetivo. Se procesa una pareja de categorías a la vez y se comprueba la solución exacta por suma. Tres corridas nuevas y una del solver anterior MITM en el mismo entorno, incluyendo inicio de proceso. Mediana nueva 2.704 s, anterior 15.127 s. Tablas principales nuevas pico aproximado de capacidad 6,857,472 bytes, anterior capacidad reservada 536,870,912 bytes. No es una medida de memoria total del proceso. Ambos métodos pueden requerir tiempo exponencial. Esta comparación es un único caso, no garantía de velocidad.
8. Nonograma 50x50 histórico: autómata de líneas V4 extendido con ramas por patrones completos (hasta seis patrones compatibles) y poda exacta. Sigue abierto tras 8 s: 23,643 nodos, 4,465 ramas por categorías de línea. No se declara insoluble.

## Resumen
738 consultas principales correctas (642 reutilizables y 96 Sudoku 9x9), 200 controles pequeños adicionales, 10 consultas de 50 triángulos y el caso suma de 50 resuelto. La nueva versión no es simplemente una ejecución de V4 sobre los mismos 225 casos; combina técnicas por representación. MDD puede explotar en espacio y tiempo según orden y estructura, especialmente para SAT y cobertura. En algunos casos (sudoku 4x4, cobertura 12) la representación tiene más memoria que guardar soluciones completas. En otros (coloreo 16, paridad, componentes, sumas acotadas), la compresión es fuerte. Memoria del índice Python incluye grafo retenido y diccionario de nodos; no el pico de construcción, ni copias de ejecución C++.

Los resultados por consulta, tiempos CPU/reloj, conteos, memoria y estado de presupuesto se incluyen como JSON. Variación temporal y sobrecostes de Python/ctypes afectan las medidas de microsegundos. La idea no demuestra igualdad de complejidad asintótica; un método universal debe garantizar preparación, espacio y consulta polinómicos en todas las instancias de una familia NP-completa.
