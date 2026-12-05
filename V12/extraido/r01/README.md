# DECANTA — Rama ChatGPT, primera contribución independiente
Fecha de corte común: 2026-12-05 (Chile). Huella SHA-256 del ZIP V11: 59d82595a27cea4f468b7ae9f33111f0f7f06c97a312cf3d96a7ea3481c3274e.
Esta rama NO pertenece al paquete común enviado a las otras IA. Mantenerla cerrada hasta que las ramas independientes entreguen sus propios informes. No se usaron avances de las demás IA.

## Dictamen
Primer aporte concreto: extender el conjunto de teorías tratables de V11 con una teoría de estructura de hipergrafos (árboles de join). En lugar de requerir que las restricciones compartan operaciones algebraicas, considerar cómo comparten variables. Se añade un certificado computable de reparación basado en el déficit de intersección de un bosque de ámbitos. La teoría de joins acíclicos y los cutsets son conocidos. La derivación híbrida es un aporte a DECANTA, no una afirmación de descubrimiento científico original.

El motor nuevo resuelve exactamente (conteo y testigo) el caso de falsación exactly-one de V11 y una variante negativa a escalas mayores. Esto no demuestra nada sobre P=NP general: otros ámbitos densos exigen muchos pines según este modelo, incluso si otra teoría resuelve el problema trivialmente. No se modificó V11 original. Este es un primer resultado de la rama, no la auditoría exhaustiva externa que se pide a las demás IA.

## Reproducción
Python 3.10+ estándar:
    python validar.py
La salida sobrescribe resultados.json. El log original está incluido. Las pruebas comparan conteos con enumeración independiente, fórmulas y reconocimiento de bosque por enumeración. Los tiempos no incluyen crear los casos ni los oráculos, pero sí normalizar la instancia, construir el bosque, evaluación de todos los pines y reconstrucción/verificación interna del testigo. No se mide RSS. Semilla 20261205. No se usó aprendizaje.

## Literatura primaria
- Beeri, Fagin, Maier y Yannakakis. On the Desirability of Acyclic Database Schemes (1983). https://cse.unl.edu/~choueiry/Documents/jacm83a.pdf
- Yannakakis. Algorithms for Acyclic Database Schemes (1981), actas VLDB: https://www.vldb.org/dblp/db/conf/vldb/Yannakakis81.html
- Bernstein y Chiu. Using Semi-Joins to Solve Relational Queries (1981); leer también antecedentes sobre semijoins en el artículo de 1983.
- La caracterización por árbol de peso máximo también se conoce en la literatura de árboles de unión; no se reclama novedad. Ver referencia a Maier en https://starai.cs.ucla.edu/papers/ZhengICDT26.pdf (Teorema 11).

## Enunciado y demostración

Sea un CSP con n variables de dominio q y m relaciones explícitas R_i con ámbitos S_i. Las filas repetidas deben deduplicarse; se rechazan ámbitos con variables repetidas o valores fuera de dominio. El grafo de ámbitos tiene vértices i y aristas ij de peso |S_i∩S_j| cuando este es positivo. Para cada variable v sea d_v el número de ámbitos que la contienen. Sea F un bosque generador de cada componente de ese grafo. La cantidad e_v(F) de aristas del bosque cuyos extremos contienen v es a lo sumo d_v−1, puesto que el subgrafo inducido por los d_v vértices es un bosque. Tiene exactamente c_v=d_v−e_v(F) componentes.

Definimos
    D(F) = ∑_{v:d_v>0}(d_v−1) − ∑_{ij∈F}|S_i∩S_j|
         = ∑_{v:d_v>0}(c_v−1) ≥ 0.
El primer término no depende del bosque. Por tanto, Kruskal máximo minimiza D(F) sobre todos los bosques generadores. D=0 si y solo si existe un bosque con propiedad de intersección conexa (running intersection) para todos los ámbitos; es una caracterización conocida de aciclicidad α. No se requiere que el grafo de intersecciones sea un árbol; puede tener cliques.

Para D>0, fijar B={v:c_v>1}. |B|≤D. Tras fijar una asignación a B, quitar sus coordenadas de todas las tablas y mantener el mismo bosque: toda variable libre tiene su subárbol de apariciones conectado, pues su c_v era 1. El bosque sigue válido como estructura de join aunque algunas aristas tengan intersección vacía. No se requiere recomputar el óptimo. En particular, para toda asignación a B el problema restante tiene bosque de join certificado.

Para una raíz arbitraria por componente, sea M_i(a) el número de extensiones válidas de una asignación a al separador entre i y su padre. Para cada fila r∈R_i compatible con los pines, se multiplica ∏_{j hijo de i} M_j(r|_{S_j∩S_i sin B}); se suma en M_i según la proyección de r al separador padre. Los árboles de apariciones conectados garantizan que cualquier variable compartida entre subárboles hijos está en S_i o fijada globalmente. Por tanto las extensiones condicionadas son independientes y el producto no duplica ni omite testigos. Cada fila distinta representa subconjuntos disjuntos de asignaciones del subárbol. En raíces se usa separador vacío, se multiplican componentes y se multiplica q por cada variable no mencionada. Guardar una fila de peso positivo por clave permite reconstrucción descendente. Si todas las ramas tienen conteo cero, UNSAT; si alguna tiene peso positivo, reconstruir y verificar testigo. Sumar los conteos de las q^|B| asignaciones a B es exacto porque las ramas forman una partición del universo.

El trabajo de construir el grafo puede ser O(∑d_v²) pares, y ordenar las aristas es polinómico; todas las claves de mensajes son proyecciones de filas explícitas. Cada rama necesita trabajo polinómico en n, L (tamaño explícito en bits) y log q con operaciones sobre enteros de hasta O(n log q) bits. Las consultas a diccionarios podrían reemplazarse por búsquedas ordenadas para una cota determinista; el prototipo usa hash de Python. Por consiguiente, para un problema con n variables explícitas, q fijo y |B|=O(log L) (suficientemente D=O(log L)), el algoritmo es de tiempo polinómico, **incluida la obtención del certificado B**. Para q variable, exigir q^|B| polinómico en n,L. La cota en términos de D puede ser muy floja; minimizar D no garantiza minimizar cantidad de variables de B. No presupone que el número de pines sea pequeño para SAT general. No es prueba universal.

El código implementa exactamente esta construcción. Para un bosque fijo, B es el conjunto necesario y suficiente para eliminar las apariciones desconectadas dentro de ese bosque por pines completos; un B más pequeño puede existir con otro bosque o al transformar/reducir ámbitos. El motor limita enumeración por cap y devuelve UNKNOWN fuera de dicho presupuesto. Las coincidencias pueden requerir almacenamiento de enteros grandes; no se equipara número de categorías a memoria ni a tiempo.

## Evidencia de la primera ronda
- 1200 CSP pequeños aleatorios, dominios 2 o 3, 0–8 variables, con relaciones arbitrarias, duplicados, ámbitos vacíos y variables libres. 1200 conteos exactos contra enumeración, 454 SAT, 746 UNSAT; 75 casos requirieron B no vacío. Algunos casos se resuelven directamente por relación vacía.
- 400 casos acíclicos construidos con ámbitos que comparten subconjunto de un padre y variables frescas, orden permutado. 400 exactos y D=0, sin cortes. Oráculo exhaustivo independiente.
- 100 familias de ámbitos pequeños: peso del bosque comparado con máximo obtenido enumerando todos los árboles generadores del grafo completo con aristas de peso cero admitidas. 100 coincidencias.
- 8 tamaños de la cadena exactly-one de V11 y 8 variantes contradictorias (24–24.576 variables). Todas exactas con B vacío. Fórmula independiente: todas las primeras variables iguales; si 1 hay una asignación, si 0 cada bloque tiene dos elecciones, total 2^m+1. Pines incompatibles en extremos dan cero. Los tiempos de ejecución se registran en JSON. El V11 anterior informó UNKNOWN en los 5 primeros tamaños para su motor de decisión; no es comparación temporal de la misma tarea ni garantía frente a solver directo especializado.
- Ciclos de igualdades vs una desigualdad, 6 tamaños hasta 2048 variables: exactamente 2 vs 0 soluciones con un pin calculado. El ciclo negativo exhibe el problema de usar solo consistencia local por pares; todos los ámbitos son localmente compatibles.
- Control adversarial: 12 variables, todos los pares con igualdad. El motor de bosque con cap=2 devuelve UNKNOWN; la solución real tiene exactamente 2 testigos. La clase XOR/Horn de V11 o unión de conjuntos resolvería directamente. Integrar ambas rutas podría ayudar, sin universalidad.

## Siguiente etapa y falsación
- Buscar transformaciones de ámbitos (absorber relaciones contenidas, detectar equivalencias funcionales, proyecciones reversibles) antes de construir el bosque.
- Intentar elegir B de menor cardinalidad que el obtenido por máxima suma de intersecciones; encontrar contraejemplos que distingan mínimo déficit de mínimo número de variables desconectadas.
- Combinar con cierre algebraico: aciclicidad permite todo tipo de relaciones locales, aunque no compartan polimorfismos; algebra puede resolver relaciones acopladas cuyos ámbitos son cíclicos. Banco adversarial incluirá Tseitin, 3SAT aleatorio y grafos expansores, además de controles de conteo.
- Medir bit-cost y memoria total en familias donde el número de filas locales o apariciones crece. No dar por hecho que todos los CSP tienen cobertura acíclica pequeña. Intentar refutar cualquier extensión universal de esta idea antes de formularla.
