# DECANTA v2: conocimiento estructural y búsqueda adaptativa

Investigación experimental sobre la idea de Francisco Roldán: utilizar conocimiento previo y descubrir estructuras reutilizables para reducir la distancia entre encontrar y comprobar soluciones. El motor es un solucionador exacto de problemas finitos de satisfacción de restricciones (CSP) con límites de recursos, no una demostración de P = NP.

## Reproducción
Python 3.10+; NumPy y SciPy (HiGHS como oráculo independiente para 3-SAT, cobertura exacta y coloreo). El motor adaptativo no requiere SciPy.
```bash
python -m pip install numpy scipy
python prueba.py
python estres.py
python verifica_adaptativo.py
```
Semillas 20261204, 20261205 y 777. Los tiempos se miden en el equipo de ejecución y no incluyen generar el CSP u obtener la respuesta del oráculo. Cada caso tiene un límite de 3 s y 200.000 nodos (comprobaciones periódicas; puede excederse ligeramente). Se comparten conocimientos locales dentro de cada ejecución de la muestra. Los cachés tienen límites de entradas por tipo, no un límite global garantizado de RAM. No es una comparación con los mejores solucionadores especializados.

## Motor: adaptativo.py
- Representación: variables de dominio finito uniforme, restricciones mediante tablas de tuplas permitidas (sin duplicados); codificación externa específica de cada familia.
- Descubre restricciones all-different (cliques de desigualdades; búsqueda de cliques limitada); propaga sus consecuencias con emparejamiento bipartito perfecto y alcanzabilidad por ciclos alternantes, sin enumerar permutaciones.
- Compila tablas como máscaras de bits y guarda soportes, incluyendo patrones de emparejamiento normalizados por permutación de variables.
- Propagación incremental hasta punto fijo; separa componentes residuales independientes y reutiliza sus resultados exactos o truncados al límite de conteo.
- Política adaptativa: para tablas largas (>=7 variables), utiliza peso por conflictos y puede ramificar sobre tuplas completas cuando quedan de 2 a 8 alternativas con >=3 variables activas. Para las demás, escoge una variable con dominio mínimo y alta conectividad. La búsqueda restante puede ser exponencial.
- `status=exact`: número exacto de soluciones menor que el límite solicitado; `capped`: al menos tantas como el límite (para decisión, 1 significa SAT; para unicidad, 2 significa al menos dos); `budget`: no determinado. Los testigos se verifican contra todas las restricciones originales.
- La búsqueda de clique, la deducción, la búsqueda residual, la verificación final y la compilación interna se incluyen en el tiempo; datos y reducciones externas no.
- El conteo de componentes se basa en variables activas y restricciones comunes, productos de conteos, y normalización exacta de componentes pequeños (no un algoritmo general de isomorfía).
- Las tablas y los patrones de caché no representan un catálogo de respuestas de los problemas de prueba.

## Evidencia
`resultados_base.json`: versión previa a ramificar por tuplas, 175/176 casos de ocho familias, más dos ejecuciones de control.
`resultados.json`: 176/176 en la misma muestra tras ajustar la política observando el fallo del nonograma. Sudoku 64 de 17 pistas y 32 extremos, 18 3-SAT, 9 coloreo, 9 cobertura exacta, 12 cuadrados latinos, 12 nonogramas, 11 caminos hamiltonianos, 9 suma de subconjuntos. Los controles de factorización (50 triángulos, 6^50 soluciones) son adicionales. Los sudokus se cuentan hasta 2 y se comparan con respuestas únicas verificadas previamente. Los demás problemas de la muestra se evalúan en decisión/exhibición de testigo, no en conteo total ni unicidad.
`resultados_estres.json`: 5/15 nuevas pruebas con la política congelada; 10 sin resolver dentro del límite. Dos SAT de 150/200, dos palomares grandes, dos Hamilton de 36 y cuatro sumas con números de ocho cifras agotan el presupuesto; nonogramas de 20/25, por ejemplo, sí se resuelven. Las sumas se contrastan por encuentro a mitad de camino, los casos plantados tienen respuesta por construcción y los negativos de palomar y articulación son matemáticamente imposibles.
`verificacion_adaptativo.json`: 100 instancias nuevas, 400 comparaciones de conteo exhaustivo (4 estrategias), 184 decisiones por tuplas. Además, prueba.py incluye 250 CSP pequeños y 500 verificaciones exhaustivas del emparejamiento.
`sudokus.json`: muestra de experimentos anteriores (96 únicos), incluye respuestas solo para comparación, no como entrada al solucionador. Se adjunta licencia de los datos Tdoku heredada del experimento anterior.
`caso_nonograma_dificil.json`, `reintento_nonograma.json`: caso y comparación de las tres estrategias en el fallo inicial.

## Limitaciones
No se deduce complejidad asintótica de muestras finitas. Las pruebas plantadas pueden ser más fáciles que los peores casos adversarios. Las tablas explícitas de gran aridad pueden requerir espacio exponencial y la reducción a CSP puede esconder una estructura fácil en otra representación. Algunos casos negativos son triviales por construcción, a fin de probar la corrección; las pruebas de estrés muestran que no todos se deducen eficientemente. No se mide aún memoria máxima ni se incluye coste completo de generar todas las representaciones. Las mejoras son una integración experimental de técnicas conocidas, no un reclamo de novedad matemática.

## Antecedentes
- Régin, J.-C. (1994). A Filtering Algorithm for Constraints of Difference in CSPs. https://aaai.org/Papers/AAAI/1994/AAAI94-055.pdf
- Bacchus, Dalmao y Pitassi (2003/2004). Algorithms and Complexity Results for #SAT and Bayesian Inference. https://www.cs.toronto.edu/~fbacchus/Papers/BDPFOCS2004.pdf
- Darwiche y Marquis (2002). A Knowledge Compilation Map. https://arxiv.org/abs/1106.1819
