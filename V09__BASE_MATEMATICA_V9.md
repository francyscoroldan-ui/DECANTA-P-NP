# DECANTA V9 — álgebra no lineal y conocimiento por bloques
Francisco Roldán, 5 de diciembre de 2026.

## 1. Representación
V9 extiende V8 a polinomios booleanos y productos de bloques independientes. Es una integración de conceptos establecidos, no una prueba de P=NP ni una declaración de originalidad de la teoría clásica. No se entrena con soluciones.

Trabajamos en R=GF(2)[x_1,...,x_n]/(x_i²-x_i). Cada monomio se representa por un conjunto de variables; sumar es XOR de conjuntos de monomios y multiplicar monomios es unión de soportes. Cada función booleana tiene forma normal algebraica (ANF) única, obtenida por inversión de Möbius sobre subconjuntos. Una tabla de restricciones se codifica como indicador de violación, p(x)=0 si se permite la tupla, p(x)=1 si no. La transformación es exacta; los polinomios escritos directamente no requieren tabla de verdad.

## 2. Eliminación exacta de variable
Escribimos cada ecuación p_j=x A_j(y)+B_j(y), separando términos que contienen x. Para una asignación fija de y, A_j=0 exige B_j=0 y A_j=1 exige x=B_j. Existe x compatible si y solo si
B_j(1+A_j)=0 para todo j,
A_i B_j + A_j B_i=0 para todo par i,j.
Las primeras condiciones son necesarias y suficientes para las ecuaciones de coeficiente cero; las segundas igualan las exigencias de las ecuaciones de coeficiente uno. Si todos los A_j son cero y las condiciones se cumplen, hay dos extensiones; si alguno vale uno y son compatibles, hay exactamente una. Si son incompatibles, cero. **No se puede multiplicar el conteo proyectado por un factor constante en general.** project_one implementa la proyección existencial, validada exhaustivamente sobre pequeñas funciones. El motor de conteo utiliza eliminaciones funcionales, convolución y ramas exactas, no una proyección con multiplicidad variable como si preservara el conteo.

Caso funcional: dada x+f(y)=0, sustituir x=f(y) en las demás ecuaciones produce una biyección entre soluciones. Guardar las definiciones y reconstruir en orden inverso. Tras sustituir en A x+B, |A||f|+|B| es una cota al número de términos antes de cancelar. Se rechazan expansiones sobre el presupuesto conservando las ecuaciones originales.

**Lotes seguros.** Dos eliminaciones cuyas ecuaciones incidentes son disjuntas conmutan: ninguna cambia la definición o las ecuaciones de la otra; las definiciones no se refieren a otra variable del lote (de lo contrario compartirían ecuación). Seleccionar un conjunto de transformaciones compatibles permite actualizar el sistema una sola vez por ronda. Es una mejora algorítmica de preparación, no una cota universal de eficiencia.

**Lifting.** Multiplicar una ecuación por un monomio y sumar ecuaciones válidas conserva validez. Se tratan los monomios como columnas y se elimina mediante Gauss; una fila 1=0 es prueba de contradicción. Un sistema elevado compatible no garantiza solución, pues columnas de productos no son variables libres. El módulo lift genera una ronda de múltiplos por variables hasta grado 3, con tope; conserva consecuencias afines y comprueba su procedencia. No es una base de Gröbner general ni saturación completa de cálculo polinomial. Ejemplo: xy=0, xz=1, y+z=0 es contradictorio; sumar xy, xz+1 y x(y+z) da 1=0. El espacio de monomios de grado ≤d tiene dimensión sum_{j=0}^d C(n,j), polinómica para d fijo y exponencial al admitir todo grado. Existen cotas inferiores conocidas de grado de refutación; no se demuestra que grado 3 baste siempre.

## 3. Teorema de categorías no lineales por bloques
Un sistema de m ecuaciones ANF puede escribirse como
sum_B f_B(x_B)=b (suma XOR en GF(2)^m),
si los bloques B tienen variables disjuntas y cada monomio no constante pertenece a uno de ellos. Obtenemos bloques por componentes de incidencia de monomios que comparten variables. Cada monomio contribuye mediante un vector de coeficientes a las ecuaciones. Las constantes pasan a b; f_B(0)=0. Variables libres multiplican el conteo por 2^libres.

Para cada bloque calcular D_B(s)=#{x_B:f_B(x_B)=s} y un testigo por salida. Un monomio de k variables con vector c no nulo tiene D_B(0)=2^k-1 y D_B(c)=1; no requiere enumeración. Para otros bloques el prototipo enumera hasta 12 variables locales. Si no puede calcular una distribución, se recurre a V8 o condicionamiento polinomial con presupuesto.

La convolución XOR (D*E)(r)=sum_s D(s)E(r+s) es exacta por independencia de las variables. La entrada b cuenta las soluciones. Guardar un testigo por estado permite reconstruir una solución; las asignaciones no se cuentan dos veces porque cada producto de conteos corresponde a elecciones independientes y cada salida local es determinista.

### Mínimo de categorías en orden fijo
Para un corte de bloques, R_P y R_F son conjuntos de salidas vectoriales alcanzables sumando los bloques pasados y futuros. El número mínimo de categorías con continuación no vacía es
K_i=|(b+R_P) ∩ R_F|.
Prueba: el pasado produce b+s, que debe pertenecer a R_F. Cada residuo distinto exige una salida futura distinta; sus conjuntos no vacíos de continuaciones son disjuntos, por lo cual no se pueden fusionar en una representación determinista que respete ese orden. Conservar el residuo basta. No es una cota de cualquier algoritmo o representación, ni del tamaño de un programa.

Sea U=span(R_P), V=span(R_F). Entonces
K_i ≤ 2^(rank U+rank V-rank(U+V)),
pues la intersección está contenida en la intersección de dos espacios afines. Si cada imagen local f_B es subespacio, sus sumas también lo son y la igualdad de V8 se recupera en sistemas compatibles, incluso si f_B es función no lineal. Para imágenes generales la cota puede ser estricta: f(x,y)=(x,xy) tiene tres salidas {(0,0),(1,0),(1,1)} y rango 2. Dos bloques iguales con objetivo cero tienen tres categorías en su corte, no cuatro.

La implementación aplica el filtro de pertenencia a la envolvente lineal futura. Si cada imagen local es subespacio, el filtro es exacto. Para rango total ≤10 y trabajo acotado, calcula conjuntos alcanzables futuros exactos, certificando el mínimo por orden de bloques sin que las imágenes sean lineales. El indicador exact_minimal_by_block_order describe esas condiciones, no un óptimo global de todos los órdenes.

### Criterio polinómico suficiente
Si las distribuciones locales se construyen en tiempo polinómico (por ejemplo bloques de O(log n) variables o monomios individuales) y se obtiene en tiempo polinómico un orden cuyo max_i(rank U+rank V-rank(U+V))=O(log n), el DP exacto tiene cantidad polinómica de estados y transiciones. Los conteos tienen O(n) bits; costes de bases, aritmética y reconstrucción son polinómicos. O(1) de ancho da categorías simultáneas constantes, no necesariamente tiempo lineal en bits. El criterio depende de la estructura de las reglas, no de muestras. No se sabe garantizar representación y preparación polinómicas para todos los problemas NP-completos.

### Oráculo de conteo independiente
Ortogonalidad de caracteres de GF(2)^m:
Z(b)=2^-m sum_h (-1)^(h·b) product_B sum_{x_B} (-1)^(h·f_B(x_B)).
Se sigue de que 2^-m sum_h (-1)^(h·(b+s)) es 1 si s=b y 0 si no. Para XOR de k productos independientes de dos bits, cada producto tiene tres entradas con salida 0 y una con salida 1; paridad impar da (4^k-2^k)/2. No se enumeran las soluciones completas.

## 4. Índice reutilizable
Cada hoja de un árbol balanceado conserva dos conteos correspondientes a salidas AND según las pistas actuales. Los nodos combinan por convolución. Cambiar una pista modifica una hoja y O(log k) ancestros (operaciones de árbol, no tiempo en bits). Leer la raíz da el conteo global; reconstruir una asignación sigue hijos de conteos positivos. No se guardan respuestas a consultas anteriores. Extraer n símbolos explícitos cuesta al menos n escrituras. Los enteros grandes, preparación y rollback se contabilizan por separado.

## 5. Resultados reproducibles
- 596 instancias; 1746 ejecuciones correctas: 256 relaciones de tres bits, 300 ANF aleatorios hasta nueve variables, 40 controles históricos. Las 21 instancias de dominio no binario preservan V8, no son nuevos algoritmos ANF. Modos sin álgebra, con álgebra sin lifting y ambos, para las binarias. Conteos y testigos contrastados. Se contrastan por enumeración las consecuencias de lifting en los casos nuevos. 4096 comprobaciones de proyección (3072 relaciones de tres bits y 1024 pares de ecuaciones de dos bits).
- 29 controles de escala. XOR de 8192 AND (16384 variables) y paridad impar: máximo 2 categorías, 32766 transiciones, ~0,16–0,17 s frío. 1024 monomios de hasta 5 variables, 8 ecuaciones globales y 3610 variables: máximo 256 categorías, ~0,13–0,14 s. Conteo verificado por fórmula de caracteres. Un monomio de 16384 variables se cuenta sin enumeración; grado alto por sí solo no determina dificultad.
- Circuito de 2048 variables (512 pares de entradas, productos y paridad acumulada): 1024 variables eliminadas biyectivamente, 11 rondas; 2 categorías tras la reducción. Comparación de lote frente a eliminación individual en una misma ejecución: 4,034890 s vs 0,032693 s (123,42x). Ambas exactas. Los tamaños 512 y 1024 obtuvieron 33x y 66x. Son aceleraciones del prototipo en una familia estructurada, no garantía universal.
- Rango alto: 1024 ecuaciones independientes AND(x_i,y_i)=AND(z_i,w_i) (4096 variables). Hay 10^1024 soluciones. Por orden agrupado, rango de corte 1, máximo 2 categorías, 6144 transiciones, ~0,077 s. Un orden que procese todos los primeros pares AND y luego todos los segundos exige exactamente 2^1024 categorías en el corte intermedio, pues ambas partes pueden producir todo vector de 1024 bits. Es una demostración, no materialización física.
- Índice: 150 consultas distintas en cinco tamaños; verificadas por fórmula independiente y verificador de testigos. En 16384 variables, construir índice ~10,79 ms; actualización+lectura del conteo ~0,274 ms, extracción ~5,195 ms, verificación ~0,859 ms, rollback ~0,318 ms (medianas aritméticas por columna salvo preparación única). Mediana de ratios individuales (actualización+extracción)/verificación=6,32. El conteo aislado cuesta menos que verificar un testigo completo en esta prueba, pero no son operaciones equivalentes. El ratio completo excluye construcción y rollback; se registran por separado. Pistas unarias de 3–12 variables.
- Multiplicación: circuito genérico de productos sintéticos diminutos. V8 agotó 1,5 s con factores de 8 bits; V9 resolvió casos de 3 a 9 bits por factor (8 bits ~0,10 s; 9 bits ~0,99 s); a 10 bits agotó 1,5 s y otro intento de 5 s. Un caso por tamaño, verificado por conteo por división exhaustiva y producto. No se usaron claves reales; no es avance criptográfico, y el método sigue muy por detrás de los algoritmos aritméticos especializados. Timeout significa sin conclusión.
Los tiempos son mediciones puntuales de reloj, no cotas. Los JSON y logs documentan la cronología; las corridas de la implementación por lotes y la ruta secuencial coinciden en respuestas, no en tiempos. La certificación adicional de imagen-subespacio se incorporó tras el cotejo de lotes, índices y producto; se repitieron la validación general y escala después de añadirla.

## 6. Estado matemático
Extendemos el criterio exacto de conocimiento mínimo a relaciones no lineales bajo representación por bloques. Puede haber enormes conjuntos de soluciones con fronteras pequeñas; también pueden existir ecuaciones no separables, bloques grandes o un coste de preparación exponencial. El caso general exige un algoritmo uniforme de decisión, incluyendo UNSAT, para todo SAT. El éxito en familias estructuradas o la factorización por sí sola no demostrarían P=NP.

## Antecedentes primarios
- Clegg, Edmonds, Impagliazzo (1996), Using the Groebner Basis Algorithm to Find Proofs of Unsatisfiability. https://doi.org/10.1145/237814.237860
- Brickenstein et al. (2009), PolyBoRi: A framework for Gröbner-basis computations with Boolean polynomials. https://doi.org/10.1016/j.jsc.2008.02.017
- Impagliazzo, Pudlák, Sgall (1997), Lower Bounds for the Polynomial Calculus and the Groebner Basis Algorithm. https://eccc.weizmann.ac.il/report/1997/042/
- Forney, Minimal Trellises and the State Space Theorem (antecedente V8). https://ocw.mit.edu/courses/6-451-principles-of-digital-communication-ii-spring-2005/1b67ae9f5c124c3bd56c8649afa5af47_chap10.pdf
