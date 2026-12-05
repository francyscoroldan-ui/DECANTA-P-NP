# DECANTA V3 — reconocimiento y representación adaptativa

Investigación experimental de la hipótesis de Francisco Roldán sobre la relación entre conocimiento, representación y esfuerzo computacional. No demuestra P=NP y las técnicas incorporadas tienen antecedentes conocidos.

## Reproducción
Python 3.10+, g++ con C++17, NumPy/SciPy para los oráculos de regresión. El motor nativo no depende de SciPy; los generadores de pruebas sí.
```bash
make
python repite_estres.py
python regresion.py
python nivel2.py
python nivel3.py
python valida_v3.py
```
El benchmark usa el mismo límite nominal de 3 segundos. Se compila antes de medir. Se incluye reconocimiento, procesamiento, resolución y verificación interna de testigos. No se incluye el coste de generar el problema o sus oráculos externos; el presupuesto es cooperativo (no un límite de proceso absolutamente estricto: se puede exceder ligeramente, y en la implementación anterior de tablas se excedió mucho). No se ha medido RAM máxima del proceso, solo límites de estructuras específicas. Los tiempos dependen de máquina, versión y carga.

## API
`universal.solve(n, q, cs, limit=1, knowledge=None, seconds=3)`.
Las variables son 0..n-1, los valores 0..q-1. Constraint es una relación extensional, Clause una disyunción de literales compacta (solo booleanos), RunConstraint una condición de sucesiones de unos compacta (booleanos). Las entradas válidas no tienen variables repetidas dentro de una misma restricción ni tuplas fuera de dominio. No se proporcionan etiquetas de familia, semillas de construcción ni respuestas esperadas.
- `capped`: al menos limit soluciones (con limit=1, SAT).
- `exact`: se determinó el conteo exacto menor que limit (con limit=1, UNSAT).
- `budget`: sin conclusión; jamás equivale a UNSAT.
- Los reconocedores especializados operan en decisión (limit=1); para contar o verificar unicidad se conserva V2. Los testigos se validan con las reglas originales.
- Caches locales de V2. Las reglas de reconocimiento se introdujeron observando fallos anteriores. No se afirma generalización sin límites.

## Qué cambia
1. Detecta grupos de cláusulas positivas disjuntas y cliques de incompatibilidad, recuperando recursos y reduciendo exactamente a emparejamiento. Hall permite detectar déficits sin enumerar.
2. Reconoce tablas locales afines y grupos de cláusulas que codifican la misma tabla de paridad; elimina variables mediante álgebra GF(2). Para 2-SAT utiliza componentes fuertemente conexas del grafo de implicación.
3. Recupera circuitos de sumadores binarios cuya topología y tabla de verdad corresponden exactamente a una suma ponderada de subconjuntos; utiliza congruencias, DP por bitsets, o encuentro a mitad de camino. El backend C++ limita la tabla a 46 elementos (hasta 128 MiB de pares). Con al menos 15 s restantes, puede usar variante de 50 elementos (hasta 512 MiB de pares); otros costes de memoria se añaden.
4. Reconoce permutaciones y relaciones de adyacencia simétrica repetidas en una cadena; deduce conectividad y separadores de 1 o 2 vértices (Tarjan), prueba construcción por rotaciones de extremos y continúa con DFS exacto si es necesario.
5. Para CNF general, búsqueda local de testigos y CDCL exacto (literales vigilados, primer UIP, actividad, reinicios). La búsqueda local no certifica UNSAT.
6. Reconoce tablas largas de secuencias completas o acepta una restricción compacta explícita, recuperando un autómata que propaga dominios con bitsets y prueba alternativas con lookahead. Para n>=1600 usa sondeo amplio sin cálculo de probabilidades.
7. Conserva las deducciones genéricas, factorización y conteo de V2. Compilación de tablas grandes con buffers lineales, evitando el copiado repetido de enteros gigantes.

## Resultados
- `resultados_v3_regresion.json`: 176/176 casos de la muestra V2 y 2/2 ejecuciones de control, incluyendo unicidad de 96 sudokus; las 250 comprobaciones exhaustivas de CSP y 500 de emparejamiento de V2 se repiten.
- `resultados_v3_estres.json`: 15/15 de las antiguas pruebas de estrés (5/15 V2), incluidos los diez fallidos.
- `resultados_nivel2_inicial.json`: 14/19 antes de nuevas mejoras; 3 SAT agotaron ~3s y 2 tablas no llegaron a compilarse dentro del límite (46 y 155 s). `resultados_nivel2.json`: 19/19 con las mejoras. En los nonogramas de 30/32 se cambió el formato de entrada de tablas explícitas a restricciones compactas exactamente equivalentes; se declara este cambio y no se comparan como mismo coste de entrada. Las tablas previas de 20/25 sí se reconocen directamente. Nuevos casos permutan variables y orden de restricciones.
- `resultados_nivel3_inicial.json`: 10/15. `resultados_nivel3_intermedio.json`: 12/15. `resultados_nivel3.json`: 13/15 bajo límite nominal de 3 s (incluye 5.000 SAT, 6.000 variables con XOR oculto, 500 grupos, 200 vértices, suma de 46 números y nonograma 40x40).
- `resultado_suma_50_extendido.json`: testigo de suma de 50 números de 15 dígitos en 14,8 s, 30 s permitidos, límite de tabla 512 MiB; reconstrucción y verificación de las 5.655 variables del circuito. No se cuenta en el éxito de 3 s. Reproducir con `python prueba_extendida.py`.
- `resultado_regular_50_extendido.json`: el nonograma 50x50 permanece abierto para el motor; 20 s y 37.721 nodos; cinco reinicios adicionales de 3s tampoco concluyen (`resultados_reinicios_regular.json`).
- `resultado_automata_sat.json`: codificación alternativa exacta a SAT de ese caso (104.936 variables, 360.576 cláusulas), backend externo Z3 vía C API, 20 s de búsqueda, tampoco concluye. Opcional: `python automata_sat.py` con libz3 instalado. No se usa en DECANTA núcleo ni cuenta como éxito.
- `validacion_v3.json`: 1.200 comprobaciones independientes, por enumeración exhaustiva o formulación directa de asignación, incluidas 250 de CDCL directamente, 100 autómatas, 60 caminos y 120 sumas. Todas coincidieron. Verificadores SAT de testigo no certifican por sí mismos UNSAT; los casos negativos usan oráculos matemáticos o enumerativos y las pruebas de regresión usan HiGHS, según la columna oracle.

## Interpretación
El éxito se debe a recuperar estructura y cambiar de representación; los problemas con solución plantada son una prueba de capacidad, no de peor caso. Reconocer un patrón no implica que todas las instancias admitan una representación compacta o que pueda encontrarse en tiempo polinómico. CDCL, MITM y los pasos de búsqueda aún pueden necesitar tiempo exponencial. No es evaluación frente a los mejores solucionadores especializados, ni prueba de P=NP. La complejidad de la representación debe contabilizarse, especialmente al codificar tablas explícitas.

## Antecedentes (técnicas, no reclamos de originalidad)
- Moskewicz et al. Chaff: Engineering an Efficient SAT Solver (2001). https://www.cs.cmu.edu/~emc/15-820A/reading/chaff.pdf
- Horowitz y Sahni. Computing Partitions with Applications to the Knapsack Problem (1974). https://cise.ufl.edu/~sahni/papers/computingPartitions.pdf
- Régin. A Filtering Algorithm for Constraints of Difference in CSPs (1994). https://aaai.org/Papers/AAAI/1994/AAAI94-055.pdf
- Darwiche y Marquis. A Knowledge Compilation Map (2002). https://arxiv.org/abs/1106.1819

Los datos Sudoku heredados se incluyen exclusivamente para validación, con su licencia.
