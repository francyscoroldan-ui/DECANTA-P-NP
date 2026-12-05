# DECANTA V6 — categorías adaptativas y propagación bidireccional
Fecha local Chile: 4 de diciembre de 2026.
Continuación de DECANTA V5. Investigación experimental de la hipótesis de Francisco Roldán: representar posibilidades por categorías y equivalencias matemáticas en vez de catálogos planos. No constituye demostración de P=NP ni algoritmo de tiempo polinómico universal.

## Reproducción
Python 3.12, compilador C++17 GCC; no necesita servicios externos.
```bash
g++ -O3 -std=c++17 -shared -fPIC native_categories.cpp -o libcategories.so
g++ -O3 -std=c++17 -shared -fPIC navigator6.cpp -o libnavigator6.so
g++ -O3 -std=c++17 -shared -fPIC adaptive6.cpp -o libadaptive6.so
g++ -O3 -std=c++17 -shared -fPIC sudoku6.cpp -o libsudoku6.so
g++ -O3 -std=c++17 -shared -fPIC local_categories.cpp -o liblocalcats.so
g++ -O3 -std=c++17 subset6.cpp -o subset6
g++ -O3 -std=c++17 nonogram6.cpp -o nonogram6
python test_adaptive6.py
python test_localcats.py
python test_localcats_optimized.py
python test_sudoku6.py
python test_subset6.py
python test_subset_more.py
python test_nonogram6.py
python stress_more.py
python verify6.py
```
Los archivos V4/V5 recuperados se incluyen como dependencias y referencias. Datos Sudoku con licencia Tdoku adjunta. Los tiempos varían según equipo y carga. Algunas pruebas se ejecutaron en momentos diferentes, no se usan comparaciones cruzadas de microsegundos como garantías.

## Cambios
- Ruta unaria: restringe dominios y navega DAG reducido directamente; memoriza descartes por nodo durante una consulta, sin almacenar respuestas a futuras consultas.
- Propagación bidireccional: tablas de consulta filtran dominios y el DAG de conocimiento propaga soporte de prefijos y sufijos. Se ramifica únicamente en variables relevantes. Ruta de consulta binaria de aridad mayor que 1; demás rutas seleccionadas por estructura, no por etiqueta o solución.
- Si un DAG base excede 300.000 nodos o el límite de operaciones, se utiliza una representación de categorías locales. El método conserva las restricciones originales o las reemplaza por conjunciones locales equivalentes. La variante optimizada solo agrupa si la máscara local no crece respecto a máscaras separadas. Esta estrategia es un fallback de memoria; agrupar no resulta siempre más rápido que propagación con restricciones individuales.
- Sudoku 9x9: categorías (celda, fila-dígito, columna-dígito, bloque-dígito) con nueve bits cada una, tablas estáticas de incidencias, propagación y conteo truncado a 2. Baseline DLX V5.
- Subset sum: los residuos de cuatro bloques permiten procesar una categoría complementaria por vez. Número de residuos adaptado a la cantidad de elementos; memoria principal aproximada por capacidad de vectores de sumas y máscaras, no memoria total.
- Nonograma: autómatas finitos por línea de V5, categorías de patrones con soporte exacto; mensajes probabilísticos entre líneas mediante sum-product, amortiguación y elección de ramas. Las probabilidades solo ordenan la búsqueda; todas las reglas siguen aplicándose exactamente. La verificación comprueba las pistas completas.

## Evidencia y límites
- resultados_adaptive6.json: 242 consultas de regresión, 242 correctas, cronometradas con V5 en el mismo entorno. 160 consultas nuevas de DAG preparado, todas correctas frente a oráculo independiente. Cuatro grupos no pudieron compilar DAG: SAT 42 variables, cuadrado latino 5x5, Hamiltoniano 12, matching 16. La ruta local los resolvió (40 consultas) además de 60 nuevas de SAT hasta 80, coloreo hasta 80 y cobertura exacta hasta 120. Los 100 resultados se comprobaron contra un solucionador de referencia independiente. El baseline sin agrupación también los resolvió; los grupos la mayoría de veces fueron más lentos. La variante de agrupación optimizada se prueba en las mismas 100 consultas y no debe contarse como 100 problemas adicionales.
- Las consultas con más de 64 filas permitidas usan superposición simbólica Python, no el kernel nativo. En resultados_adaptive6.json se etiqueta symbolic_overlay. La ruta fuerte y la ruta adaptativa inicial tuvieron pruebas exploratorias parciales; se guardan resultados_nav6.json y logs; esa ejecución preliminar se detuvo ante una tabla >64 filas. Se corrigió mediante fallback y se completó el arnés final. La selección final se basó en regresión y se probó en otros tamaños. Las mediciones nativas preparan representaciones antes del lote y amortizan estructuras de navegación; first_us incluye la llamada inicial, no preparar el DAG/encoding, que se mide o documenta por separado. No se conserva solución previa.
- resultados_sudoku6.json: 352 ejecuciones correctas con unicidad, 64 de 17 pistas, 32 extremos, 256 muestra histórica (las muestras pueden solaparse). Comparación V5 en 96. 17 pistas mediana ~12,8 us; mejora relativa ~4,04x; extremos ~1,78x. La relación con verificar incluye unicidad vs verificador de testigo, no tareas idénticas.
- resultados_subset6.json, resultados_subset_more.json: 9 casos, 8 resueltos (50 histórico, 52,54,56,58,60,62,64; pesos de 15 dígitos), uno sin concluir (60, solución plantada de 12 elementos, 10s). Todos los testigos se comprueban por suma. Mayor tamaño no implica mayor dificultad, los objetivos plantados pueden admitir múltiples soluciones; no hay garantía de tiempo polinómico. Memoria principal del ejemplo 64 ~13,28 MB (no pico RSS, no overhead de los vectores). Cada uno de los casos nuevos usa semilla indicada en su script.
- resultados_nonogram6.json y resultados_nonogram_stress.json: histórico 50x50 resuelto, verificado por las 100 pistas. Tres repeticiones adicionales ~0,548–0,557s; V4 sin resolver en 20s, V5 en 8s. Cuatro nuevos casos pseudoaleatorios 50x50,55x55,60x60,62x62: los cuatro quedan abiertos al límite de 10s, no se deduce imposibilidad. La mejora grande se confirma solo en el caso histórico. No se compara como ratio exacto contra un timeout.
- validacion6.json: 300 controles aleatorios pequeños, conteo completo por fuerza bruta y comprobación de decisión y testigo de las rutas adaptativa y local.
- El control de 100 triángulos independientes representa 6^100 posibilidades con 702 nodos; el problema se factoriza y no representa la dificultad general. El modelo sigue pudiendo explotar con acoplamiento. La comparación de dificultad se hace con V5 (sus modelos reutilizables), no implica superar todos los tamaños de V4, que tenía kernels especializados mayores, ni repetir íntegramente sus 225 casos.

## Interpretación
Se ha avanzado en compresión, reutilización y velocidad en familias concretas y se resolvió el antiguo nonograma abierto. Sin embargo, las categorías tienen costos de preparación, almacenamiento y filtrado; en algunos casos aumentan el costo. La factorización de problemas o el orden de variables pueden determinar si la representación es manejable. El objetivo de igualdad asintótica exige cotas polinómicas para entradas arbitrarias y sus peores casos, aún no demostradas.
