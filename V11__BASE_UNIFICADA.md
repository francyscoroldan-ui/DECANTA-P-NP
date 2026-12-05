# DECANTA V11 — Base unificada y programa de falsación
2026-12-05

## Alcance y estado

Dirección de investigación: P=NP mediante transformaciones estructurales certificadas, sin entrenamiento ni catálogo de respuestas. No prueba P=NP ni P≠NP. Los kernels usados son resultados conocidos. Se deriva y prueba una caracterización precisa de backdoors para las operaciones booleanas implementadas, sin reclamar prioridad científica. Se añaden dos motores realmente ejecutados y una familia donde elegir teorías distintas por rama reduce drásticamente la cantidad de variables condicionadas. El catálogo adjunto contiene 64 casos relacionados; no todos se implementaron. Las comparaciones conceptuales con DECANTA previo no constituyen un benchmark entre versiones; no se registró aquí un tiempo comparable para los mismos objetivos de conteo.

## 1. Hipótesis estructural (no demostrada)

Una instancia I posee una representación R, semántica de sus testigos y una medida de costo L en bits. Buscar:

1. Invariante suficiente que habilite un algoritmo polinómico exacto (cierre, rango, submodularidad, intercambio, convexidad, ancho fijo, etc.).
2. Obstrucciones explícitas a ese invariante, y transformaciones que las eliminen: condicionamiento, cociente, sustitución invertible, contracción, separación, relajación exacta.
3. Certificar preservación de factibilidad, reconstrucción de testigos y cobertura de todas las posibilidades para una respuesta negativa. Para optimización, preservar el valor o usar cotas duales exactas.
4. Elegir una teoría distinta por componente o rama si es útil.
5. Contabilizar búsqueda del invariante, construcción de representaciones, número de ramas, tamaño de coeficientes, pruebas y reconstrucción.

Suficiencia operacional: si existe un procedimiento uniforme que a partir de cualquier SAT de tamaño L construye en poly(L) un DAG/árbol de reducciones verificadas, con suma polinómica de tamaños y costos de los nodos (incluyendo reconocimiento) y hojas exactas polinómicas, y reconstruye un testigo en costo polinómico, entonces SAT está en P y P=NP. Es una condición suficiente, no un avance por sí sola: reexpresa el reto como una obligación de construir dicho procedimiento. Una reducción puede ramificar con OR (alguna asignación sirve), descomponer en AND de componentes independientes, o usar equivalencias. Los conjuntos de ramas deben cubrir la semántica, no meramente incluir una solución si ya se conoce. Reducir una medida a lo largo de cada ruta no basta si nacen exponencialmente muchas rutas. No basta demostrar la mera existencia de representaciones pequeñas si encontrarlas es difícil.

Condición concreta para una subfamilia: si las relaciones locales son explícitas, las aridades están acotadas, y existe un backdoor fuerte de tamaño O(log L) hacia una de las cuatro operaciones de V11, el siguiente algoritmo es polinómico en L en esa subfamilia (incluye búsqueda del backdoor). La familia de SAT general no ha sido demostrada poseer esa propiedad.

## 2. Teorema local de hipergrafos de obstrucción

Para cada relación R de aridad r y operación idempotente f aplicable componente a componente, considere una tupla de entradas a1,...,at pertenecientes a R tal que f(a1,...,at) no pertenece a R. Sea D(a1,...,at) el conjunto de posiciones en el que no todas las entradas coinciden. Traducir las posiciones a las variables globales de la restricción. Construir H_f con todas esas hiperaristas, pudiendo retirar superconjuntos redundantes.

**Lema.** Un conjunto B es un backdoor fuerte local hacia el cierre por f si y solo si B intersecta cada arista de H_f. Se entiende por fuerte local que, para toda asignación a B, cada relación restringida individualmente es cerrada por f, incluso si una de ellas es vacía. No se exige aquí que el problema residual sea factible.

**Necesidad.** Si B no intersecta D, todas las entradas de la violación coinciden en las variables fijadas de esa restricción. Fijarlas con esos valores preserva las entradas. Por idempotencia, la salida coincide con los mismos valores fijos pero sigue fuera de R. Su proyección sobre las coordenadas libres viola el cierre de la fibra: si estuviese en la fibra, la salida completa estaría en R, contradicción.

**Suficiencia.** Si una fibra tiene una violación, levantar sus entradas añadiendo los valores fijos comunes produce entradas de R. La salida completa coincide con los valores fijados por idempotencia; su pertenencia a R equivaldría a pertenencia de la salida libre a la fibra. Es una violación de R con D disjunto de B. Contradicción.

Para AND, OR, mayoría de tres y XOR de tres, las tuplas repetidas no son violaciones y las operaciones son simétricas. Enumerar parejas o ternas de filas explícitas cuesta polinomio de la representación, en contraste con expandir tablas implícitas exponenciales. Para búsqueda de B de tamaño <=k, tomar una arista no cubierta, probar cada uno de sus <=d miembros, y eliminar aristas cubiertas. O(d^k poly(L)) con d aridad máxima; ramas de asignación O(2^k poly(L)). Se usan bitsets y una cota inferior por aristas disjuntas. No se presupone que SAT general tenga k pequeño. Si B es grande, puede ser exponencial.

Operaciones: AND caracteriza Horn, OR dual Horn, mayoría relaciones definibles por 2-CNF (bijunctive), XOR ternario relaciones afines; además se prueban los modelos constantes. Cada componente puede usar su propio kernel. Estos son los seis casos tratables booleanos de Schaefer. El caso de relaciones vacías se detecta como UNSAT.

## 3. Separación de backdoors homogéneos y heterogéneos

Para m bloques disjuntos de tres variables, comparten una variable g. La restricción de un bloque es la relación: si g=0, todos los triples salvo 111; si g=1, los triples de paridad par. Añadir un pin al primer bit de cada bloque a 1. Ambos casos tienen solución. Para una versión NO, fijar también los otros dos bits del primer bloque a 1.

La primera fibra es AND-cerrada y viola OR, mayoría, XOR. La segunda es XOR-cerrada y viola AND, OR, mayoría. Se verifica directamente enumerando las 8 filas. Para cada una de las cuatro operaciones existe una violación que permanece dentro de una fibra de g en cada bloque; el conjunto D de esa violación excluye g. Por el lema, todo backdoor fuerte local hacia una única operación toca al menos una variable de cada bloque, y |B|>=m. En cambio, fijar solo g conduce en sus ramas a Horn o a XOR-SAT, ambos tratables. El pin elimina el modelo todo-0 y ambas fibras excluyen 111. No demuestra una cota inferior para todo algoritmo posible, solamente para esta noción de corte por cierre homogéneo.

m=1024: n=3073, 2048 restricciones antes de dos pines extra del control NO; cota inferior homogénea 1024 y corte heterogéneo 1. Se encontraron ambas respuestas mediante búsqueda por frecuencia de violaciones. La estrategia heterogénea implementada examina sólo las ocho variables candidatas principales y profundidad acotada; puede fallar aunque exista una estructura eficiente. En particular devuelve UNKNOWN cuando no encuentra ruta, no una respuesta inventada.

## 4. Cruce de conocimiento: energía, paridad y dualidad

Minimizar sumas de costos unarios enteros y de pares binarios. Para una tabla E_ij, definir delta = E01+E10-E00-E11. Submodularidad equivale a delta>=0. Cambiar coordenadas x_i=y_i XOR s_i invierte el signo de delta exactamente cuando cambia una sola de las dos variables. Los pares con delta no nulo requieren s_i XOR s_j = [delta<0]. Resolver estas ecuaciones por recorrido de grafos; una inconsistencia equivale a un ciclo con paridad de signos incompatible. De ahí se obtiene una obstrucción explícita. Se combinan costos paralelos antes de clasificarlos.

Con signos balanceados, cada tabla se representa por constante E00, término lineal (E11-E01)x_i + (E01-E00)x_j y término delta*x_i*(1-x_j). Transformar lineales en aristas a terminales ajustando constantes, y usar flujo máximo/corte mínimo. El flujo factible con valor igual al corte certifica optimalidad de la energía transformada. Evaluar también el testigo reconstruido en la energía original.

Si se elimina un conjunto B de k variables y el grafo restante queda balanceado, fijarlas vuelve las interacciones incidentes unarias o constantes. Resolver todas las 2^k ramas exactamente. Con B dado, O(2^k poly(L)); el método de búsqueda de V11 toma un ciclo incompatible y ramifica por sus vértices, por lo que puede costar O(n^k poly(L)), no afirmar FPT para el detector. Caso general incluye problemas de optimización NP-difíciles y no se resuelve en P mediante este solo cambio de coordenadas.

Este ejemplo une (i) selección de representación (ii) obstrucción localizable (iii) condicionamiento (iv) algoritmo de una disciplina distinta (v) certificado dual.

## 5. Experimentos ejecutados

Validación exhaustiva de clasificación de relaciones de aridades 1..4: 4+16+256+65536=65812. Reconocedores independientes comprueban cierre mediante caracterizaciones alternativas. 8192 verificaciones de la equivalencia del lema en aridad tres (todas relaciones x operaciones x cortes). 1024 mínimos hitting set contrastados con enumeración. 1800 CSP pequeños al azar confrontados con enumeración de testigos; 1799 decididos correctamente, 1 desconocido, 0 decisiones incorrectas. 2507 comprobaciones de kernels individuales. No son muestras independientes de la complejidad asintótica.

Escala sintetizada: 34 ejecuciones booleanas y 8 optimizaciones grandes, más 800 optimizaciones pequeñas. Hipercubos de cláusulas positivas con pines hasta n=4096, cadenas Horn hasta n=32768, XOR hasta n=8192, bloques heterogéneos hasta n=3073. Respuestas SAT y UNSAT esperadas verificadas con construcciones independientes; modelos evaluados sobre todas las restricciones. Hipercubo antes adversarial para conteo/OBDD: ahora decisión por dual Horn; distinto objetivo, no comparar tiempos como si se contaran modelos.

800 energías de 2..8 variables contrastadas con fuerza bruta: 800 óptimos correctos, 701 sin condicionamiento, 84 corte de una variable, 15 corte de dos. Rejilla cambiada de coordenadas de 4096 variables y 8064 pares: mínimo certificado 37933. Hub frustrado con 2049 variables y 4095 pares: mínimo certificado 11581, dos ramas. Las energías grandes se verifican con igualdad de flujo y corte, no por enumeración.

Tiempos observados son de una máquina/ejecución y no establecen cotas teóricas; el temporizador del solver booleano inicia tras normalizar la entrada. El registro conserva los resultados completos. Las pruebas no incluyen SAT aleatorio grande, RSA real, ni Sudoku generalizado. No extrapolar.

## 6. Falsación y próximos criterios

Contraejemplo a la conjetura simplista «toda instancia se hace tratable con pocos pines de cierre»: m bloques exactly-one de 3 variables unidos por igualdades entre los primeros bits. Es SAT por construcción (todos los primeros bits 1, otros 0). Cada bloque sin condicionar tiene una relación que viola los cuatro cierres y no acepta constantes. Para volver cada relación local compatible con un mismo cierre se requiere tocar cada bloque; la familia también bloquea cualquier ruta positiva de descomposición directa por estas seis firmas que deje un bloque intacto. Se ejecutó n=24..384, todos UNKNOWN bajo k<=4 y profundidad adaptativa 1. No es una cota inferior para otros métodos: la instancia tiene una solución obvia y admite otras reducciones eficientes. Es un control contra el propio mecanismo de V11.

Separaciones conocidas: #2SAT y permanente muestran que encontrar un testigo no implica contar; Unique-SAT muestra que aislar una respuesta no garantiza una técnica clásica polinómica (reducción aleatorizada de Valiant–Vazirani); factorización no equivale a primalidad ni a un NP-completo establecido. La dicotomía CSP clasifica plantillas finitas fijas; no da un algoritmo P para la mitad NP-completa, ni por sí sola un bound uniforme si el lenguaje y dominio crecen. Complejidad de prueba: P=NP implicaría NP=coNP, pero existencia de certificados proposicionales polinómicamente acotados para tautologías equivale a NP=coNP, que no basta para P=NP. Relativización, pruebas naturales (bajo hipótesis) y algebrización deben vigilarse, no tomarse como refutación de P=NP. ETH también es una hipótesis, no teorema.

## 7. Metodologías a incorporar

| Prioridad | Concepto | Qué cambia | Prueba exigida |
|---|---|---|---|
| 1 | Polimorfismos Taylor, absorción, subpotencias | Dominio no booleano; evitar depender de una de 4 firmas | Clasificar dominios 3..5 con plantillas fijas, controles difíciles; distinguir costos de detectar y resolver |
| 2 | Intercambio y contracción | Resolver por reparación de testigos parciales, no solo pines | Matroides, matching general, Hall y certificados explícitos |
| 3 | Polimorfismos fraccionales y dualidad | Detectar relajaciones exactas, incorporar VCSP | Comparar LP básica con fuerza bruta; exhibir brechas de integralidad |
| 4 | Separadores y backdoor depth | Reducir costo global en lugar de tamaño de un único corte | Descomposiciones conjuntas y contabilidad de todos los nodos |
| 5 | Automorfismos + normalización | Colapsar estados equivalentes preservando testigos | Comparar simetría detectada vs costo de detección |
| 6 | Pruebas y certificados UNSAT | Medir costo real de resultados negativos | Extraer pruebas reproducibles, probar familias que exigen pruebas grandes en sistemas limitados |
| 7 | Integración y adversarios | Evitar sesgo de casos favorables | SAT aleatorio en transición, Tseitin, pigeonhole, exact-one, Sudoku generalizado; publicar UNKNOWN y bit-cost |

Objetivo de investigación específico: encontrar reducciones estructurales que reparen una obstrucción sin enumerar asignaciones y demostrar un presupuesto global polinómico. La validación del código actual no resuelve ese objetivo. Una familia que obliga a crecer exponencialmente a un motor es una refutación de ese motor, no de P=NP.

## 8. Literatura primaria y bases del catálogo

- Schaefer, *The Complexity of Satisfiability Problems* (1978), https://doi.org/10.1145/800133.804350
- Cook, *The P versus NP Problem*, https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf
- Karp, *Reducibility Among Combinatorial Problems* (1972), https://www.cs.umd.edu/~gasarch/BLOGPAPERS/Karp.pdf
- Bulatov, *A Dichotomy Theorem for Nonuniform CSPs* (2017), https://www.cs.sfu.ca/~abulatov/papers/focs17.pdf
- Zhuk, *A Proof of the CSP Dichotomy Conjecture* (2017), https://arxiv.org/abs/1704.01914
- Barto et al., *Minimal Taylor Algebras as a Common Framework for the Three Algebraic Approaches to the CSP*, https://arxiv.org/abs/2104.11808
- Barto y Kozik, *Constraint Satisfaction Problems of Bounded Width*, https://www.cs.cmu.edu/~odonnell/hits09/barto-kozik-bounded-width-CSPs.pdf
- Aspvall, Plass y Tarjan, *A Linear-time Algorithm for Testing the Truth of Certain Quantified Boolean Formulas*, https://doi.org/10.1016/0020-0190(79)90002-4
- Gaspers et al., *Backdoors to a Union of Tractable Classes*, https://arxiv.org/abs/1404.3675
- Gaspers et al., *Backdoors to Scattered Classes of SAT and CSP*, https://doi.org/10.1145/3014587
- Dreier, Ordyniak y Szeider, backdoor depth, https://doi.org/10.1016/j.jcss.2024.103520
- Darwiche y Marquis, *A Knowledge Compilation Map*, https://arxiv.org/abs/1106.1819
- Dijkstra, *A Note on Two Problems in Connexion with Graphs*, https://doi.org/10.1007/BF01386390
- Ford y Fulkerson, *Maximal Flow Through a Network* (1956), https://doi.org/10.4153/CJM-1956-045-5
- Edmonds, *Paths, Trees, and Flowers* (1965), https://doi.org/10.4153/CJM-1965-045-4
- Edmonds, *Matroids and the Greedy Algorithm* (1971), https://doi.org/10.1007/BF01584082
- Khachiyan, *Polynomial Algorithms in Linear Programming*, https://doi.org/10.1016/0041-5553(80)90061-0
- Hoffman y Kruskal, *Integral Boundary Points of Convex Polyhedra* (1956).
- Lenstra, *Integer Programming with a Fixed Number of Variables* (1983), https://doi.org/10.1287/moor.8.4.538
- Iwata, Fleischer y Fujishige, *A Combinatorial Strongly Polynomial Algorithm for Minimizing Submodular Functions*, https://doi.org/10.1145/502090.502096
- Kolmogorov y Zabih, *What Energy Functions Can Be Minimized via Graph Cuts?*, https://doi.org/10.1109/TPAMI.2004.1262177
- Thapper y Živný, *The Complexity of Finite-Valued CSPs*, https://arxiv.org/abs/1210.2987
- Bodlaender, *A Linear-Time Algorithm for Finding Tree-Decompositions of Small Treewidth*, https://doi.org/10.1137/S0097539793251219
- Agrawal, Kayal y Saxena, *PRIMES is in P* (2004), https://doi.org/10.4007/annals.2004.160.781
- Babai, *Graph Isomorphism in Quasipolynomial Time*, https://arxiv.org/abs/1512.03547
- Valiant, *The Complexity of Computing the Permanent*, https://doi.org/10.1016/0304-3975(79)90044-6
- Valiant, *The Complexity of Enumeration and Reliability Problems*, https://doi.org/10.1137/0208032
- Valiant y Vazirani, *NP is as Easy as Detecting Unique Solutions*, https://doi.org/10.1016/0304-3975(86)90135-0
- Kasteleyn, *The Statistics of Dimers on a Lattice* (1961).
- Yato y Seta, *Complexity and Completeness of Finding Another Solution and Its Application to Puzzles* (2003).
- Shor, *Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer*, https://arxiv.org/abs/quant-ph/9508027
- Goemans y Williamson, *Improved Approximation Algorithms for Maximum Cut and Satisfiability Problems Using Semidefinite Programming*, https://doi.org/10.1145/227683.227684
- Cook y Reckhow, *The Relative Efficiency of Propositional Proof Systems*, https://www.cs.toronto.edu/~sacook/homepage/cook_reckhow.pdf
- Baker, Gill y Solovay, *Relativizations of the P=?NP Question* (1975).
- Razborov y Rudich, *Natural Proofs* (1997).
- Aaronson y Wigderson, *Algebrization: A New Barrier in Complexity Theory*, https://www.scottaaronson.com/papers/alg.pdf
