# DECANTA V7: álgebra de conocimiento y coste de deducción
Investigación de Francisco Roldán — 5 de diciembre de 2026.

## Objeto
Convertir la hipótesis «una solución se vuelve más barata si se dispone del conocimiento adecuado» en condiciones comprobables y demostrables. No se declara P=NP, ni se presenta como novedoso el conjunto de métodos clásicos integrado aquí.

## 1. Modelo independiente de muestras
Sea x una instancia codificada en n bits, V(x,y) un verificador determinista y y un testigo de m(n) bits, con m polinómico para un problema NP. Podemos rellenar testigos más cortos mediante una codificación y longitud explícitas. Sea U={0,1}^m, S_x={y en U: V(x,y)=1}. Una categoría C es un subconjunto de U, representado mediante un lenguaje efectivamente computable: dominios, restricciones, relaciones, diagramas, intervalos, clases de congruencia o productos. Distinguir el conjunto denotado del tamaño y coste de su representación.

El conocimiento exacto K es un conjunto de relaciones, implicaciones o transformaciones con un certificado matemático de validez. El conocimiento reutilizable depende de reglas compartidas; el conocimiento específico puede depender de x, pero su construcción se carga al coste total. No se almacenan soluciones individuales como requisito de este marco.

## 2. Álgebra de operadores seguros
Un filtro F es seguro para x si para toda categoría C se cumple
S_x ∩ C ⊆ F(C) ⊆ C.
Por las dos inclusiones, S_x ∩ F(C)=S_x ∩ C. Todas las soluciones se conservan, y ningún filtro añade candidatos.

**Teorema de composición.** Cualquier composición finita de filtros seguros es segura, incluso si se eligen adaptativamente según la representación actual. Demostración: aplicar la igualdad anterior una vez por operador e inducir sobre la longitud. La intersección de dos filtros seguros sobre C también es segura. El resultado de composiciones distintas puede tener distinta representación o conjunto de candidatos; no se afirma que los filtros arbitrarios conmuten.

**Punto fijo.** En un universo finito, si cada F_i es monotónico por inclusión, contractivo y seguro, iterar todos los operadores de forma justa hasta que todos estabilicen converge al mayor punto fijo común contenido en C inicial. Cada cambio estricto elimina al menos un elemento (o un valor, en la retícula de dominios). Si D es cualquier punto fijo común bajo C inicial, D ⊆ estado actual se conserva por monotonicidad. Al finalizar, el resultado contiene a cualquier D y es él mismo punto fijo. La corrección y el punto fijo no dependen de una muestra. NO garantiza que se haya aislado S, ni que la longitud de la iteración sea polinómica en n. El resultado vale para la retícula abstracta elegida si los operadores satisfacen estas condiciones allí.

**Partición.** Si C es unión disjunta de C_1,...,C_k, S∩C es unión disjunta de S∩C_i. Contar es sumar; decidir existencia es OR; hallar testigo puede detenerse tras el primer éxito. No descartar una rama solo por probabilidad. La recursión completa de particiones estrictas y filtros seguros, terminando con verificación exacta de hojas, es correcta y completa. Puede costar exponencial.

**Producto.** Si tras fijar variables de frontera las restricciones residuales se separan entre bloques disjuntos, la relación global es el producto cartesiano de las relaciones locales; el conteo es producto de conteos y existencia es AND. Demostración por asignación: una tupla global satisface todas las reglas si y solo si cada proyección satisface todas las reglas de su bloque. Las variables libres son bloques sin reglas.

**Proyección.** Eliminando v de una relación R, recuperar la relación de existencia en las restantes variables mediante ∃v R. Para conteo, usar semianillo de enteros no negativos: multiplicar los factores incidentes a v y sumar sobre v. Por distributividad, repetir elimina todas las variables y da el número exacto de soluciones. Para extraer testigo, guardar soporte o reconstruir por proyecciones/prefijos; contar exacto puede ser más difícil que decidir.

**Cociente.** Para un orden fijo de variables y prefijos a,b de igual longitud, definir a~b si sus lenguajes de continuaciones L_a={z:V(x,az)=1} y L_b son idénticos. Es equivalencia. Un DAG de decisión determinista puede fusionar ambos estados sin pérdida precisamente cuando son equivalentes (para esa profundidad y semántica). Si fueran distintos, existiría una continuación z con respuesta diferente. El número de clases no vacías da una cota inferior de estados distinguibles de frontera del DAG ordenado; compartir transiciones y omitir variables irrelevantes puede reducir otros nodos. Representar la equivalencia mediante reglas eficaces es distinto de comprobarla por enumeración. Los MDD/BDD realizan esta idea; no se atribuye su invención a DECANTA.

**Transformaciones especializadas.** Un cambio de representación debe preservar el conjunto de soluciones mediante una biyección, proyección existencial con reconstrucción de testigo, o reducción con equivalencia de decisión y reconstrucción verificable. Una heurística solo puede ordenar ramas; un fallo por tiempo es UNKNOWN, nunca UNSAT. Una respuesta positiva debe verificarse en las restricciones originales. Una respuesta negativa exige un procedimiento completo o certificado correcto.

## 3. Modelo de coste, no de cronómetro únicamente
T_total(x)=T_reconocer(x)+T_construir(K,x)+T_deducir(K,x)+T_reconstruir(x).
También registrar espacio máximo, tamaño de K, número de bits y coste aritmético. Un índice reutilizado en Q consultas amortiza su construcción por Q; no elimina ese coste. Una tabla exponencial escondida en «conocimiento previo» no satisface P=NP. Incluso consejo dependiente solo de longitud y de tamaño polinómico (P/poly) no implica por sí mismo un algoritmo uniforme P.

Para un problema con frontera/separador de ancho w y dominio q, la eliminación por un orden que induce bolsas de tamaño ≤w+1, con restricciones explícitas y operaciones de decisión booleanas, usa O(poly(n,L) q^(w+1)) tiempo y espacio acotado por tablas intermedias; L es tamaño de restricciones. Para conteo, multiplicaciones/sumas de enteros con longitud O(m log q) bits si se conserva el conteo de asignaciones de las variables eliminadas. Esta cota proviene de enumerar estados de frontera, NO de soluciones completas. Es polinómica si el ancho y q obedecen q^(w+1)≤poly(n) y hallar tal orden también es polinómico. El orden heurístico del motor no ofrece esa última garantía para todos los problemas. Una representación de bajo ancho es conocimiento útil demostrable.

### Criterio de suficiencia para P=NP
Si se construye uniformemente en tiempo polinómico, para **todo** SAT (incluidas fórmulas sin soluciones), una representación exacta de tamaño polinómico que permite decidir existencia en tiempo polinómico, entonces P=NP por el teorema Cook-Levin. Equivalentemente, basta un decidor para prefijos, puesto que la consulta con prefijo vacío decide SAT. Con un decidor polinómico, la autobúsqueda obtiene un testigo: si se sabe que hay solución, fijar sucesivamente una variable al valor 0 cuando la instancia restringida sigue siendo satisfacible, y a 1 en otro caso. O(m) consultas. El problema abierto no es escribir esta recursión sino construir el conocimiento y resolver esas consultas con coste polinómico en el peor caso. Comparar con el coste de una comprobación individual es un objetivo más fuerte que pertenencia a P.

### Dos límites demostrados del enfoque restringido
- Verificador tratado como caja negra: si hay un único testigo desconocido entre 2^m y solo se permiten interrogaciones de igualdad, un adversario puede contestar «no» a cualquier consulta distinta de su testigo. En el peor caso encontrarlo requiere 2^m-1 consultas (si se promete existencia y unicidad); verificar un candidato requiere una. Para distinguir vacío de singleton se necesitan 2^m en el peor caso. Esto no es un límite de SAT ni P≠NP: los verificadores con estructura visible pueden explotarla.
- Para la familia de 2k variables x_i,y_i con x_i=y_i, hay 2^k soluciones. En orden x_1,...,x_k,y_1,...,y_k, cada prefijo x tiene una continuación única y distinta; hay 2^k categorías de frontera y el MDD reducido completo tiene 3·2^k−1 nodos alcanzables, incluidos terminales (dos árboles de decisión/validación con separación compartida). En orden intercalado x_1,y_1,...,x_k,y_k, basta recordar un bit y el diagrama tiene 3k+2 nodos alcanzables, incluidos terminales. La cota se deriva de un nodo de decisión x y dos nodos de revisión y por pareja; el caso bloqueado tiene 2^k−1 nodos de prefijo y sum_{j=1}^k 2^j=2^(k+1)−2 nodos de sufijo más los dos terminales. Esto prueba que incluso la misma relación puede ser simple o exponencial según la representación. No prueba que todos los problemas tengan un orden eficiente.

## 4. Aritmética: conocimiento sin primos conocidos
Para compuesto impar N=pq con p,q impares, a=(p+q)/2, b=(q−p)/2. N=a²−b², por lo que a²−N es cuadrado perfecto. Para primo impar l que no divide N, sea chi_l(N)=+1 si N es residuo cuadrático no nulo y −1 si no lo es. Sea A_l={a mod l: a²−N es cuadrado mod l, incluido cero}.

**Teorema de cardinalidad.** |A_l|=(l+chi_l(N))/2.
Demostración: en el cuerpo mod l, (a−b)(a+b)=N. Hay l−1 pares ordenados (u,v) no nulos con uv=N (cada u determina v). La transformación (a,b)↔(u,v) es biyectiva porque 2 es invertible. Los a con b=0 son exactamente 1+chi_l(N). Los restantes admisibles tienen dos b opuestos. Por tanto l−1=2|A_l|−(1+chi_l(N)). Despejar.

**CRT.** Para primos impares distintos l_i que no dividen N, M=producto(l_i). En Z/MZ sobreviven exactamente producto(|A_l_i|) residuos. La densidad es producto((l_i+chi_i)/(2l_i)). Es independiente del orden, y promedia 1/2^r sobre todas las clases unidad de N mod M (r primos). En ventanas parciales de enteros esto no es una fórmula exacta del conteo de ventana. La reducción de densidad no prueba resolver factorización en tiempo polinómico: el módulo y el número total de clases también crecen, y el intervalo puede ser enorme.

**Orden óptimo condicionado.** Si se filtra todo el conjunto de residuos CRT y cada candidato cuesta lo mismo por filtro, sea f_i=|A_i|/l_i. Intercambiar dos filtros consecutivos i,j cambia el coste intermedio en B(f_i−f_j); la cardinalidad posterior es B f_i f_j en ambos órdenes. Por intercambios adyacentes, ordenar f de menor a mayor minimiza el número de candidatos examinados. Con costes por candidato c_i y f independientes, i antes que j si c_i/(1−f_i)≤c_j/(1−f_j), para 0≤f<1. No vale automáticamente para filtros dependientes, costes de preparación, bitsets SIMD u otros modelos de ejecución. El ensayo valida la variante de costes iguales exhaustivamente.

**Límite de residuos del producto.** Para cualquier módulo M con gcd(N,M)=1 y cualquier r unidad módulo M, existe exactamente una s unidad tal que rs=N mod M: s=N r^{-1} mod M. Por tanto conocer únicamente el residuo de N no descarta ninguna clase unidad posible de p al permitir cualquier clase unidad de q. Un intervalo finito, la información sobre primalidad, otras restricciones o un conjunto conocido de factores sí puede restringir esas clases. Esto explica por qué el índice RSA de primos conocidos funciona y por qué ese resultado no se extiende a factores desconocidos sin añadir conocimiento genuino. No es una demostración de imposibilidad de factorizar rápido. La factorización entera no se sabe NP-completa en el sentido usual; resolverla en P no demostraría P=NP.

No se examinaron claves externas en V7. Los ensayos aritméticos son identidades de campos y clases de residuos finitas, no intentos sobre claves reales.

## 5. Cobertura del motor y experimentos nuevos
Cada algoritmo anterior pertenece a alguna operación exacta o técnica de búsqueda:
- Sudoku exact-cover y máscaras: filtros de filas/columnas/cajas y partición por menor soporte.
- SAT local: priorización, solo testigo verificado; CDCL: deducción de cláusulas, partición y retroceso.
- Paridad: álgebra lineal/eliminación, relación afín; una contradicción lineal puede certificar UNSAT.
- Matching y Hall: representación de grafo, augmentación y certificado estructural.
- Hamilton: grafo, restricciones de permutación/conectividad y búsqueda.
- Nonogramas: autómata por línea, propagación y partición; puntuaciones probabilísticas solo ordenan.
- Subset-sum: estados alcanzables de DP, división MITM y combinación de sumas parciales, congruencias.
- MDD: cociente y conjunción; tablas agrupadas: join/proyección de relaciones; componentes: producto.
- RSA sintético previo: Fermat y rueda de residuos (filtros y verificación), Pollard-Brent y SIQS (rutas algebraicas distintas), árbol de productos/GCD e índice de residuos de factores conocidos (categorías exactas condicionadas al conjunto). Las rutas no son todas funciones intercambiables ni todos los pares tienen dominio compatible.
El archivo incorpora las versiones históricas como motores separados y no afirma una única implementación que ejecute literalmente todas las combinaciones arbitrarias de esos kernels. La V7 ejecuta exhaustivamente todas las combinaciones finitas y bien tipadas especificadas a continuación.

### Experimento CSP exacto
Tres filtros opcionales: P=propagación por tablas; J=join local exacto redundante y propagación (máx. 80 joins, aridad ≤4, tabla potencial ≤256); L=sondeo por contradicción mediante propagación P. Todos los subconjuntos ordenados: 1+3+6+6=16. Para cada orden se recorre hasta punto fijo (o contradicción). Descomposición residual activada/desactivada; cuatro backends: S=DFS, M=DFS con memoización de dominios completos, V=eliminación sum-product, D=MDD. 16×2×4=128 estrategias. El chequeo base de compatibilidad nunca se desactiva. Los backends V/D se invocan tras filtros y descomposición; no se inventa un orden ilegal de kernels. El join externo se prepara una vez por caso y se registra aparte (en subcomponentes, construcción en tiempo de ejecución).

40 instancias, 11 familias (SAT, coloración, cobertura, paridad, suma de subconjuntos, matching, Hamilton, nonograma, sudoku 4×4, cuadrado latino, componentes). 30 satisfacibles y 10 insatisfacibles. Se comprueba conteo exacto, no solo testigo: 5.120/5.120. Oráculo independiente por enumeración exhaustiva para instancias pequeñas, enumeración de permutaciones de filas para sudoku/latino, fórmula 6^k para componentes. La semilla se utiliza para generar los problemas, no para ajustar el método.
- Base DFS sin filtros opcionales ni componentes: ~229 ms agregados.
- P+DFS+componentes: ~75 ms.
- P+MDD+componentes: ~76 ms.
- P+eliminación+componentes: ~135 ms.
- P→J→L+DFS+componentes: ~589 ms, menos nodos pero más trabajo.
- En cuatro triángulos independientes, 1.296 soluciones: P+DFS pasa de 2.332 a 41 visitas al activar componentes (~191 ms a ~2 ms en esta ejecución). No es aceleración universal. Las visitas incluyen subresoluciones, no son operaciones de mismo coste.
- Memoización de dominios completos: 0 hits en 16×2×40=1.280 ejecuciones M; cero hits. El estado incluye valores fijados y por eso rara vez puede repetirse en un árbol. Hay que memoizar relaciones residuales equivalentes para conseguir la compresión estructural.
- Reejecución del planificador V4 nativo para las mismas 40 instancias: 40/40 decisiones, todos los testigos positivos verificados. No se comparan esos tiempos de decisión contra los de conteo exacto V7.
Los tiempos son orientativos de una ejecución (CPU compartida); no incluyen generación del oráculo ni el join externo por cada llamada. No son ratio de verificación y no se proclama mejora asintótica.

### Experimento aritmético exhaustivo
53 primos impares hasta 251; 6.026 casos (l,N mod l distinto de cero) para la fórmula de cardinalidad y 983.668 verificaciones de clases unidad de producto. M=3×5×7×11×13=15.015; las 5.760 clases unidad de N, 326 subconjuntos ordenados de los cinco filtros, 1.877.760 comparaciones. Todos los conteos concuerdan; cada orden llega al mismo conjunto que el orden canónico. Para los cinco filtros sobreviven entre 180 y 1.008 clases, media 469,21875 (exactamente 1/32 en promedio). Las 120 permutaciones completas se compararon por clase; el orden deducido por densidades logra el mínimo trabajo en todas ellas, con 146.191.500 unidades de trabajo agregado frente a 167.567.400 de cualquier orden fijo, reducción aproximada 12,76%; las unidades son cardinalidades antes de cada filtro, NO ciclos de CPU ni tiempo de factorización.

### Experimento estructural
La familia igualdad descrita antes se compiló para k hasta 128 con orden intercalado; cero errores de conteo. Para k≤12 se compiló también el orden bloqueado; las cifras coinciden con las fórmulas. Por ejemplo, k=12: 38 contra 12.287 nodos alcanzables. Para k=128: 386 nodos alcanzables, 24.770 asignados durante la construcción y 2^128 soluciones; el ancho bloqueado de 2^128 es una deducción, no se intentó construir ese diagrama. Se mide el tamaño alcanzable y el trabajo de construcción por separado.

## 6. Conclusión y problema matemático restante
No elegir la técnica por cuántas muestras ganó, sino por certificados de estructura que se puedan obtener de la entrada. La hipótesis queda formulada así: encontrar una representación uniforme de relaciones residuales con tamaño y coste polinómicos para toda instancia SAT, junto a transformaciones correctas de construcción y consulta. El marco es universal en corrección y completo con búsqueda finita; su eficiencia es condicional. Una composición de filtros de coste polinómico no garantiza coste total polinómico si hay exponencialmente muchos estados o si cada proyección es costosa. Ni el éxito RSA en una colección conocida ni el catálogo de sudoku son suficientes para probarlo. El experimento finito prueba la implementación en controles; los teoremas se justifican por inducción, álgebra y distributividad independientemente de controles.

## Fuentes primarias y antecedentes
- Stephen Cook (1971), The Complexity of Theorem-Proving Procedures. DOI: https://doi.org/10.1145/800157.805047
- Alan Mackworth (1977), Consistency in Networks of Relations. https://www.cs.ubc.ca/~mack/Publications/AI77.pdf
- Randal Bryant (1986), Graph-Based Algorithms for Boolean Function Manipulation. https://www.cs.tufts.edu/comp/150FP/archive/randall-bryant/bdds.pdf
