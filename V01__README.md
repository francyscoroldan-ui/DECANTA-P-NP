# DECANTA-CSP — investigación experimental de Francisco Roldán
4 de diciembre de 2026, Chile. Este trabajo estudia conocimiento previo, compresión, orden estructural y costo de resolver problemas de restricciones. No pretende demostrar P=NP ni atribuir novedad científica a técnicas conocidas.

## Resultado
Se implementó un formato común (variables, dominios finitos y relaciones admitidas) y cuatro operaciones:
1. Deducir consecuencias locales y globales: propagación de soporte, extracción automática de cliques en restricciones de desigualdad y soporte de correspondencias all-different.
2. Fijar variables determinadas, proyectar relaciones y eliminar restricciones redundantes.
3. Separar componentes independientes y representar cada dominio por índices locales.
4. Intersectar diagramas de decisión multivaluados reducidos; cuando superan el presupuesto, probar programación dinámica de frontera. La extracción de un testigo recorre el diagrama ya construido. La construcción puede ser exponencial.

### Pruebas
- 102 consultas sobre bases compartidas de cuatro familias: 12 Sudoku 4x4, 30 3-SAT, 30 coloración con tres colores, 30 cobertura exacta (restricciones exactamente-uno). 74 satisfacibles, 28 no satisfacibles, 18 con solución única. Todos los conteos coincidieron entre diagramas y frontera, y el motor común completo repitió correctamente los 102. Referencia independiente con propagación/backtracking y cuenta acotada a dos (contrasta 0, 1, muchas). Las soluciones devueltas se validaron.
- 24 casos independientes, nuevos, de 30–40 variables binarias o 20–28 ternarias; 10 sin solución. Los dos motores exactos concordaron en todos y con la categoría del solucionador de referencia.
- 100 pruebas aleatorias del diagramador (dos órdenes) y otras 200 del motor completo, contrastadas contra enumeración exhaustiva de todos los valores.
- Sudoku 9x9 de 17 pistas: los dos motores sin reducción global llegaron al límite; inferir las 27 cliques de nueve variables y propagar resolvió el caso inicial. Muestra aleatoria separada de 64 del catálogo de 17 pistas: 43 resueltos solo mediante la propagación estructural, 20 de los 21 restantes mediante reducción residual + compilación. Total 63/64; el caso 36 (índice cero) superó presupuesto del residual. La primera variante de compilación tras restringir dominios, pero sin eliminar variables fijas, había resuelto 14 de 21. Los casos no resueltos NO se clasifican como imposibles. Resultados en JSON.
- Control de 40 variables, 20 pares de igualdades: 1.048.576 soluciones. Orden natural: límite 300.000 nodos asignados en el gestor del diagrama, sin completar. Orden guiado: 632 nodos asignados, 62 alcanzables desde raíz final. La DP de frontera alcanzó límite 100.001 estados en orden natural y solo 2 estados máximos en orden guiado. El motor de componentes encontró 20 componentes independientes y multiplicó las 20 cuentas de 2.
- El control de pares de igualdades no es un problema NP-completo: aísla el efecto del orden, no demuestra eficiencia uniforme de una clase difícil.

### Tiempos de muestra (ms, medianas observadas)
| Familia / variables | Recompilar todo | Reutilizar base | Referencia independiente (hasta 2 soluciones) | Verificar una respuesta positiva |
|---|---:|---:|---:|---:|
| Sudoku 4x4,16 | 25,626 | 0,399 | 0,984 | 0,0246 |
| 3-SAT,24 | 31,204 | 12,777 | 2,412 | 0,0371 |
| Coloración,16 | 4,608 | 3,034 | 0,592 | 0,0124 |
| Cobertura,24 | 1,129 | 0,526 | 0,272 | 0,0137 |

El conocimiento reusable reduce la mediana respecto a repetir la misma compilación, pero el método general no supera sistemáticamente el solucionador de referencia, ni iguala el costo de verificar. La consulta incluye conteo exacto; la referencia solo cuenta hasta 2; no representan exactamente la misma tarea. Las consultas comparten base y no son una muestra estadística de la clase entera. Los presupuestos son deliberadamente finitos: 300.000 nodos, 2.000.000 llamadas de intersección y 100.000 estados de frontera; el diagrama reducido inicial de 9x9 usó 150.000 nodos. Los tiempos y memoria dependen del entorno.

## Formalización y límite
Si F_i contiene las variables pasadas que todavía aparecen en alguna restricción con variables por procesar, las asignaciones pasadas que coinciden sobre F_i tienen el mismo conjunto de extensiones admisibles. Se pueden combinar sus conteos y retener un testigo. Con anchura w=max |F_i| y dominio máximo q, hay a lo sumo q^w estados de frontera. Con relaciones de aridad acotada, una cota de tiempo es factor polinómico en el tamaño de entrada multiplicado por q^(w+1), y la memoria es factor polinómico por q^w. Si q^w es polinómico, ese método es eficiente; no se ha demostrado dicha propiedad universal. Un diagrama de decisión reducido puede fusionar aún más historias si tienen exactamente el mismo comportamiento futuro. Estas son técnicas conocidas: el experimento combina sus efectos, no inventa sus fundamentos.

## Reproducción
Python 3.10+ sin dependencias de terceros.
- `python benchmark.py resultados.json`: pruebas básicas, referencia, grafos de decisión y control.
- `python segunda_prueba.py resultados.json`: frontera, casos independientes y primer 9x9.
- `python tercera_prueba.py resultados.json /ruta/catalogo17_compilado.txt`: muestra de 64 de la investigación previa. También puede usarse `muestra_64_sudokus.txt` (mismo conjunto, puede cambiar el orden).
- `python cuarta_prueba.py resultados.json`: simplificación residual.
- `python prueba_motor.py resultados.json`: motor completo, 200 oráculos pequeños y control de componentes.
- `python motor_comun.py ejemplo.json`: consulta genérica con JSON. El dominio se codifica 0..q-1. Cada restricción tiene índices `vs` y tuplas `allowed`. La salida tiene status ok y count exacto, o status budget si no se completó. Una solución se acompaña de su asignación.
- Resultados originales de esta ejecución en resultados.json.

## Antecedentes
- Randal Bryant, Graph-Based Algorithms for Boolean Function Manipulation (1986), https://doi.org/10.1109/TC.1986.1676819
- Darwiche y Marquis, A Knowledge Compilation Map (2002), https://arxiv.org/abs/1106.1819
- Eugene Freuder, Complexity of K-Tree Structured Constraint Satisfaction Problems (1990), https://cdn.aaai.org/AAAI/1990/AAAI90-001.pdf
- Rina Dechter, Mini-Buckets (1997), https://ijcai.org/proceedings/1997/187
- Kawahara et al., Frontier-Based Search for Enumerating All Constrained Subgraphs with Compressed Representation (2017), https://doi.org/10.1587/transfun.E100.A.1773
- Schaefer, The Complexity of Satisfiability Problems (1978), https://doi.org/10.1145/800133.804350
- Datos de 17 pistas proceden del catálogo de Gordon Royle, ampliado por la comunidad, distribuido en Tdoku: https://github.com/t-dillon/tdoku/blob/master/benchmarks/README.md. Las 64 soluciones provienen de las pruebas independientes del experimento anterior DECANTAR_SUDOKU.
