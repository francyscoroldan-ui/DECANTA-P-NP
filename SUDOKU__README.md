# Experimento DECANTAR — Francisco Roldán
Fecha: 4 de diciembre de 2026 (Chile).
Objetivo: investigar si identificar una solución a partir de 17 pistas puede aproximarse al costo de verificarla.

## Resultados
Muestra aleatoria (semilla 20261204) de Tdoku:
- 256 sudokus de 17 pistas: deducciones básicas, 111; plantillas, 206; plantillas y compatibilidad por pares, 225; relajación lineal, 216; unión de plantillas por pares y relajación, 243. Los 256 tenían una única solución según el solucionador de referencia. Ninguno de los 32 casos extremos se resolvió sin ramificación con los métodos probados. En todos se verificó la solución de referencia.
- Medianas 17 pistas, milisegundos: verificar 0,01298; búsqueda de referencia 0,977; decantar 6,791; decantar+pares 7,696. El verificador solo comprueba validez y pistas, no unicidad. Estos números dependen de las implementaciones, del equipo y del momento.
- Catálogo completo disponible: se comprobó la unicidad de sus 49.158 registros mediante el solucionador C++ (2,073 s reloj del proceso, excluye compilación) y se verificaron todos en Python. El índice contiene 98.316 firmas (original y transpuesta), ninguna repetida. Se consultó una transformación aleatoria por cada registro: 49.158/49.158 aciertos, cero errores, cero casos sin reconocer. Mediana de consulta 0,191946 ms, incluida validación; mediana de verificación separada 0,01363 ms; p95 de consulta 0,2461 ms. Índice Python: 17,95 s de carga, memoria pico del proceso 427.040 KiB. No incluye descarga de datos. Resultados completos en resultados.json.
- El catálogo usa cálculo previo y memoria. Es un método de recuperación de conocimiento, no una demostración de P=NP ni resolución de todo sudoku desconocido. Tdoku reporta que su colección representa todas las clases de 17 pistas bajo las simetrías usuales; este experimento verifica cada registro, no reproduce la prueba externa de exhaustividad.

## Algoritmo
1. Representar las pistas como vértices de un grafo. Las aristas codifican si dos pistas comparten fila, columna, banda, pila o número.
2. Refinar tres veces el color de cada vértice mediante un hash de su vecindario etiquetado. Ordenar colores para formar la firma independiente de nombres y de simetrías de filas/columnas.
3. Precompilar las firmas normales y transpuestas de cada puzzle conocido con su solución única. Los colores fueron distintos dentro de cada puzzle de este conjunto.
4. Buscar la firma de las 17 pistas, reconstruir la permutación de filas, columnas y dígitos, aplicar la transformación al tablero archivado y verificar explícitamente que concuerda con las reglas y pistas.
5. Si no hay correspondencia, abstenerse. Las coincidencias de hash por sí solas no son prueba de identidad.

La simetría preserva todas las relaciones usadas, por lo que la firma de las pistas no cambia bajo renombrado, permutaciones válidas de bandas/pilas y filas/columnas internas. La transposición se precalcula por separado. Una solución única sigue siendo única bajo estas transformaciones. La prueba aleatoria no enumera cada posible transformación.

El método decantar.py no necesita conocer un sudoku: representa cada dígito con 46.656 distribuciones de nueve posiciones que cumplen filas, columnas y cajas; filtra con pistas, asignaciones obligatorias y, opcionalmente, compatibilidad entre pares de dígitos. No ramifica, pero puede atascarse.

## Cómo usar
Requiere Python 3.10+ estándar. El índice requiere aproximadamente 420 MiB de RAM.
- `python resolver_catalogo.py` inicia consultas interactivas. Introduce 81 caracteres (0 o punto para vacío) con 17 pistas. La primera carga puede requerir ~18 s.
- `python decantar.py 000000010400000000020000000000050407008000300001090000300400200050100000000806000` prueba la decantación de un sudoku sin utilizar el catálogo.
- `python catalogo_completo.py catalogo17_compilado.txt resultados.json` repite las 49.158 transformaciones y actualiza las mediciones.
- Para repetir el primer benchmark, descargar data.zip desde https://github.com/t-dillon/tdoku/blob/master/data.zip y ejecutar `python benchmark.py /ruta/data.zip resultados.json`. Opcionalmente `python relajacion.py resultados.json` con scipy y numpy instalados. `python catalogo.py resultados.json` prueba 224 casos y 32 de reserva.
- Para reconstruir el catálogo de forma independiente, extraer la entrada data/puzzles2_17_clue de data.zip, conservar únicamente las líneas de 81 caracteres (dígitos, puntos), compilar `g++ -std=c++17 -O3 compilar_catalogo.cpp -o compilar_catalogo` y ejecutar `./compilar_catalogo < puzzles17.txt > catalogo17_compilado.txt`. El último campo es el número de soluciones limitado a dos.

## Fuentes y procedencia
- Tdoku, Tom Dillon y colaboradores, https://github.com/t-dillon/tdoku/blob/master/benchmarks/README.md ; data.zip, SHA-256 en resultados.json. Banco original de 17 pistas compilado por Gordon Royle y ampliado por participantes de la comunidad Sudoku. Se proporciona la licencia BSD-2-Clause del repositorio. El archivo catalogo17_compilado.txt contiene los casos publicados y soluciones calculadas en este experimento; el código no incorpora el solucionador Tdoku.
- David Eppstein, Solving Single-digit Sudoku Subproblems, https://arxiv.org/abs/1202.5074 (2012).
- Gary McGuire, Bastian Tugemann y Gilles Civario, There is no 16-Clue Sudoku, https://arxiv.org/abs/1201.0749 (2012).
- Takayuki Yato y Takahiro Seta, Complexity and Completeness of Finding Another Solution and Its Application to Puzzles, https://doi.org/10.1587/e86-a_5_1052 (2003).
- Stephen Cook, P versus NP, https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf.

## Interpretación
Para 9x9 una tabla completa es finita; todos los costos son constantes si se fija ese tamaño. El reto matemático P vs NP trata familias de tamaño creciente. Medir 14 veces el costo de validar dentro de un caso fijo no prueba igualdad de clases. Para generalizar serían necesarias cotas sobre el costo de construcción, memoria y consulta a medida que crece el tamaño, además de corrección y completitud en casos nuevos, incluso los que no tienen solución.
