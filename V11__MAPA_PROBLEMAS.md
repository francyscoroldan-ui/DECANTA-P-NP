# Mapa comparativo de problemas — DECANTA V11

Fecha: 2026-12-05. Catálogo de 64 casos/variantes, no 64 experimentos. Los resultados experimentales de esta versión están separados en resultados_*.json. P/NP se refieren a problemas de decisión; para optimización/construcción se indica el costo de la tarea correspondiente o la dificultad de su versión de decisión. P significa tiempo polinómico en la longitud en bits de la entrada, no necesariamente igual al de verificar un testigo. Las referencias al final de BASE_UNIFICADA.md proporcionan literatura primaria de las líneas principales; las filas son una síntesis, no una colección de nuevas demostraciones.

## A. Lógica, restricciones y álgebra

| Nº | Caso | Resultado conocido | Mecanismo estructural | Implicación para DECANTA |
|---:|---|---|---|---|
| 1 | SAT general CNF | NP-completo | Reducciones de Cook–Levin | Objetivo de universalidad, exige tratar NO |
| 2 | 3-SAT | NP-completo | Aridad 3 no basta para tractabilidad | Una frontera de prueba esencial |
| 3 | 2-SAT | P | Implicaciones, SCC y mayoría | Implementado V11 |
| 4 | Horn-SAT | P | Cierre por intersección, punto fijo mínimo | Implementado V11 |
| 5 | Dual-Horn-SAT | P | Cierre por unión, dualidad | Implementado V11 |
| 6 | XOR-SAT | P | Espacios afines, eliminación de Gauss sobre GF(2) | Implementado V11 |
| 7 | SAT 0-válido | P | Testigo constante 0 | Implementado V11 |
| 8 | SAT 1-válido | P | Testigo constante 1 | Implementado V11 |
| 9 | NAE-3-SAT general | NP-completo | Simetría de complemento no implica cierre útil | Falsifica «simetría basta» |
| 10 | Exact-1-in-3-SAT positivo | NP-completo | Restricción cardinal local sin los seis cierres | Familia de control de V11 |
| 11 | CSP de plantilla fija finita con polimorfismo Taylor de su núcleo idempotente | P | Dicotomía algebraica, absorción/descomposición | Generalizar operaciones a dominios no booleanos |
| 12 | CSP de plantilla fija finita sin tal propiedad | NP-completo | Interpretación de estructura booleana difícil | No prometer clasificación uniforme polinómica |
| 13 | CSP de ancho acotado (plantilla fija) | P | Consistencia local suficiente | Detectar cuándo propagación basta |
| 14 | CSP con descomposición de árbol de ancho fijo y dominio fijo | P | Separadores y DP de estados | Sistematizar interfaces en lugar de árboles de decisión lineales |
| 15 | SAT con backdoor fuerte conocido de k variables a Horn/2SAT | O(2^k poly(L)) | Condicionamiento que activa cierres | Implementado V11 |
| 16 | SAT con backdoor heterogéneo pequeño conocido | O(2^k poly(L)) para clases tratables fijas | Cada rama usa su propio solver | Implementado parcial V11 |
| 17 | SAT único (promesa de a lo sumo una solución) | No conocido en P; reducción aleatoria Valiant–Vazirani desde SAT | Aislamiento por hashes | Unicidad no certifica resolución fácil |
| 18 | #2SAT | #P-completo | Contar modelos exige más que existencia | No confundir conteo y decisión |
| 19 | #SAT | #P-completo | Suma exacta de testigos | Mantener motor de conteo separado |
| 20 | OBDD/ROBDD de ancho pequeño dado | Evaluación/conteo polinómicos en representación | Compartir estados equivalentes | V10; tamaño del diagrama puede ser exponencial |

## B. Grafos, redes y estructuras discretas

| Nº | Caso | Resultado conocido | Mecanismo estructural | Implicación para DECANTA |
|---:|---|---|---|---|
| 21 | Alcanzabilidad dirigida | P | Punto fijo sobre nodos alcanzables | Cierre como en Horn |
| 22 | Componentes conexas / SCC | P | Cociente por conectividad equivalente | Simplificación de variables dependientes |
| 23 | 2-coloración | P | Paridad de ciclos; ciclo impar certifica NO | Motor de paridad implementado para energías |
| 24 | 3-coloración general | NP-completo | La paridad ya no caracteriza factibilidad | Ampliar más allá de cierres binarios |
| 25 | Caminos mínimos (pesos no negativos) | P | Invariante de etiquetas, optimalidad local global | Módulo constructivo y certificado de distancias |
| 26 | Caminos mínimos con pesos negativos sin ciclos negativos alcanzables | P | Bellman–Ford, potenciales | Obstrucción: ciclo negativo |
| 27 | Flujo máximo | P | Camino aumentante/corte dual | Implementado V11 |
| 28 | Corte s-t mínimo con capacidades no negativas | P | Dualidad flujo-corte | Implementado V11 |
| 29 | Emparejamiento bipartito máximo | P | Caminos aumentantes; Hall/Kőnig | Aprovechar motor de Hall de versiones previas |
| 30 | Emparejamiento máximo general | P | Flores de Edmonds, contracción de ciclos | Nuevo: transformar obstrucciones en macrovariables |
| 31 | Asignación ponderada | P | Potenciales duales y emparejamiento | Incorporar dualidad de optimización |
| 32 | Árbol recubridor mínimo | P | Propiedad de corte y ciclos, intercambio | Nuevo: certificado de intercambio |
| 33 | Optimización de base ponderada de matroide dado por oráculo de independencia | Número polinómico de consultas | Axioma de intercambio y voraz | Detectar axiomas, contabilizar costo del oráculo |
| 34 | Intersección de dos matroides (oráculos) | Número polinómico de consultas | Caminos aumentantes generalizados | Ampliar Hall/matching |
| 35 | Clique de tamaño variable | NP-completo | Restricciones de pares + cardinalidad global | No basta mirar aridad |
| 36 | Conjunto independiente de tamaño variable | NP-completo | Complemento de clique | Contrastar con #independent set y factibilidad trivial sin tamaño |
| 37 | Vertex cover de tamaño variable | NP-completo | Equivalencia a conjunto independiente | Parametrizar la dificultad |
| 38 | Vertex cover parametrizado por k | FPT por árbol 2^k; kernel cuadrático sencillo | Una arista obliga a seleccionar un extremo | Analogía con hipergrafo de obstrucciones |
| 39 | Hamiltonian cycle | NP-completo | La conectividad global no es preservada por cierre simple | Buscar obstrucciones globales |
| 40 | TSP exacto (decisión por cota) | NP-completo | Variables binarias y subtours; ILP exacto puede costar exponencial | Distinguir cota y prueba de óptimo |
| 41 | TSP métrico aproximado | Algoritmos polinómicos de aproximación | Desigualdad triangular y relajación | Aproximar no equivale a decidir exacto |

## C. Optimización, geometría, aritmética y conteo

| Nº | Caso | Resultado conocido | Mecanismo estructural | Implicación para DECANTA |
|---:|---|---|---|---|
| 42 | Programación lineal racional | P | Convexidad, separación, dualidad | Nuevo: certificados duales y bit-cost |
| 43 | ILP con matriz totalmente unimodular y RHS entero | P en las condiciones de integralidad | Relajación con vértices enteros | Detectar cuándo eliminar integridad es exacto |
| 44 | ILP de dimensión fija | P | Geometría de números y dimensionamiento | La dimensión estructural importa más que magnitud |
| 45 | ILP con dimensión variable | NP-completo (factibilidad) | Discretización y no convexidad | No confundir LP con ILP |
| 46 | Minimización submodular (oráculo) | Número polinómico de consultas, y tiempo polinómico bajo oráculo eficiente y costos acotados apropiadamente | Desigualdad de submodularidad | Generalizar corte binario |
| 47 | Energía binaria de pares submodular | P | Representación por corte | Implementado V11 |
| 48 | Energía binaria de pares con cambio de signos balanceado | P | Cambio de coordenadas por ecuaciones de paridad, mincut | Implementado V11 |
| 49 | Energías de pares con k variables cuya eliminación balancea (conjunto dado) | O(2^k poly(L)) | Aislamiento de frustración + dualidad | Implementado V11; hallar corte puede costar n^k |
| 50 | Max-Cut exacto general | NP-completo (decisión) | Frustración de pares antiferromagnéticos | No todos los signos se arreglan al cambiar coordenadas |
| 51 | Max-Cut aproximado | P para factores garantizados conocidos | Relajación semidefinida | Separar heurística, aproximación y prueba exacta |
| 52 | VCSP de plantilla finita, costos racionales finitos y polimorfismo fraccional simétrico binario | P | Exactitud de LP básica (Thapper–Živný) | Generalización unificadora de algebra + convexidad |
| 53 | Pertenencia a un subespacio lineal y sistemas racionales | P | Eliminación, rango, dimensión, obstrucción lineal | V8 y V11 |
| 54 | Determinante | P | Eliminación con cancelaciones de signo | Compresión algebraica de una suma enorme |
| 55 | Permanente de matriz 0/1 | #P-completo | Suma positiva de emparejamientos | Falsifica que toda suma combinatoria se compacta |
| 56 | Conteo de emparejamientos perfectos en grafos planos | P | Orientación Pfaffiana y determinantes | La topología puede habilitar cancelaciones |
| 57 | Primalidad | P (AKS) | Identidades modulares de polinomios | Buscar propiedades globales, no listas de divisores |
| 58 | Factorización entera clásica | No conocido en FP; algoritmos subexponenciales heurísticos; decisiones naturales en NP∩coNP | Congruencias, suaves y criba; certificado fácil | No es un NP-completo establecido |
| 59 | Factorización cuántica | Tiempo polinómico cuántico (Shor) | Encontrar un período mediante interferencia | Un cambio de modelo no prueba P=NP |
| 60 | Isomorfismo de grafos | Cuasipolinómico (Babai); no se sabe P general ni NP-completitud | Grupos, simetría, cadenas de estabilizadores | Incorporar cocientes por automorfismos |
| 61 | Sudoku 9×9 fijo | Espacio finito, irrelevante asintóticamente | Restricciones all-different, propagación/matching | No extrapolar desde catálogos de 17 pistas |
| 62 | Sudoku generalizado (decisión de completación) | NP-completo | Reducciones a restricciones de tamaño variable | Caso objetivo con escalamiento real |
| 63 | Cuadrado latino parcial completado (orden variable) | NP-completo | All-different simultáneos; matching local insuficiente | Contraste con matching global |
| 64 | Subset sum con enteros binarios | NP-completo débil; DP pseudopolinómica | Conjuntos de sumas alcanzables | Medir en bits y evitar dependencia de magnitudes |

## Conclusión transversal

- Cierre (1–13, 21–24): una operación preserva factibilidad y permite reconstruir una solución sin enumerarla.
- Separación y composición (14–16, 20, 38, 44, 49): un parámetro pequeño controla el espacio residual. La dificultad puede estar en encontrar la separación.
- Intercambio y contracción (29–34): las soluciones pueden repararse localmente con garantías globales.
- Dualidad y relajación exacta (27–28, 31, 42–43, 46–52): una obstrucción puede convertirse en un certificado de optimalidad o inviabilidad.
- Cancelación y simetría (53–60): representaciones diferentes pueden evitar una explosión. Su existencia, identificación y costo son problemas distintos.
- Pares de contraste: 2SAT/#2SAT; matching/permanente; 2/3-coloración; LP/ILP; primalidad/factorización; TSP exacto/aproximado; Sudoku fijo/generalizado.

La teoría buscada debe explicar ambos lados de cada contraste, no solamente el lado fácil. En particular, el conocimiento apropiado no se reduce a una gran tabla de soluciones; son identidades, invariantes, certificados, descomposiciones y transformaciones con complejidad controlada.
