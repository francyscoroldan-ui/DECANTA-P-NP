# DECANTA V10 — Conocimiento residual y contracción algebraica
Fecha: 2026-12-05. Continuación de V9. Investigación experimental, no una demostración de P=NP.

## 1. Modelo y representación exacta

Sea P=(p_1,...,p_m) un sistema explícito de polinomios booleanos en forma normal algebraica (ANF) sobre GF(2), con x_i²=x_i. Se busca P(x)=0. Cada monomio se representa por una máscara binaria y cada vector de coeficientes por un bitset. El modelo da una representación de restricciones, no presupone muestras resueltas.

Fijado un orden de variables, en el corte i escribimos x=(a,y), pasado y futuro. Para cada prefijo factible respecto de las ecuaciones ya terminadas, definimos el lenguaje de continuación L_i(a)={y:P(a,y)=0}. Dos prefijos son equivalentes exactamente si sus lenguajes coinciden. Esta relación es una congruencia para las transiciones 0/1: si los lenguajes coinciden, sus restricciones a un valor siguiente también coinciden. Un lenguaje vacío se descarta.

El compilador representa inicialmente las ecuaciones residuales por las contribuciones de monomios iniciados. Los no iniciados son comunes a toda la capa. Al fijar una variable a 0 se elimina cada monomio que la contiene; a 1 se borra esa variable y se fusionan coeficientes mediante XOR. Cuando se termina una ecuación, su constante debe ser 0. Las mismas representaciones residuales se fusionan. Por inducción, todo camino conservado representa exactamente las asignaciones compatibles, sin perder ni añadir soluciones.

Se minimiza desde el final: dos estados no vacíos de una capa son iguales si sus dos clases sucesoras son iguales (el valor -1 significa lenguaje vacío). Esto prueba minimalidad del número de clases de continuación no vacías por capa para el orden fijado. No prueba minimalidad entre órdenes ni entre representaciones arbitrarias; diagramas de decisión ordenados son antecedentes conocidos.

Se cuenta por suma de los conteos sucesores (incluso si la clase es la misma, son valores distintos de la variable). Una solución se recupera eligiendo una sucesora de conteo positivo. Para pistas/pines parciales se suprimen las aristas no permitidas, se calcula viabilidad hacia atrás y se reconstruye hacia adelante. La preparación usa ecuaciones, no un catálogo de soluciones.

## 2. Teorema de cota estructural de rango

En el corte i, ignoremos las ecuaciones terminadas, que ya se comprobaron, y las que aún no comienzan, que son comunes. Agrupando por soporte pasado u de cada monomio,
    P(a,y) = C(y) + Σ_{u≠∅} (Π_{j∈u} a_j) G_u(y).
Los G_u son vectores de ANF en y y pueden escribirse como vectores sobre GF(2), con coordenadas (monomio futuro, ecuación activa). Sea r_i su rango lineal. Toda contribución dependiente del pasado pertenece al espacio generado por los G_u; hay a lo sumo 2^r_i elementos allí. El número de residuales distintos, y por tanto el número de lenguajes no vacíos, es ≤2^r_i. Las variables de coeficiente están correlacionadas, y residuales diferentes pueden definir el mismo lenguaje: no se afirma igualdad.

El rango se computa por eliminación de Gauss en las coordenadas explícitas, en tiempo polinómico en la entrada explícita. Si no se calcula por límite de recursos, se usa la cota segura #monomios abiertos distintos + #ecuaciones activas, pues los monomios cruzados aportan como máximo un generador cada uno y los términos completamente pasados sólo aportan constantes de ecuaciones activas.

Sea L el tamaño explícito de entrada, n el número de variables y R=max_i r_i. Una compilación para un orden dado usa a lo sumo (n+1)2^R estados crudos y un trabajo polinómico en n,L por estado (más preparación polinómica); se incluyen el tamaño de máscaras y los enteros de conteo de hasta n+1 bits. Por tanto R=O(log(n+L)) es suficiente para tiempo y espacio polinómico. La búsqueda de un buen orden no está resuelta: se prueban cuatro órdenes deterministas (natural, inverso, recorrido de adyacencias e inverso). Un buen orden suministrado es un certificado de la condición, no una solución de todos los sistemas.

## 3. Contracción cuadrática

Sea q un polinomio de grado ≤2 sobre GF(2). Si q contiene xy, escribimos
    q(x,y,z)=xy+xL(z)+yM(z)+R(z)
             =(x+M(z))(y+L(z)) + R(z)+L(z)M(z).
L y M son afines. El cambio (x,y,z) -> (x+M,y+L,z) es biyectivo. El residual en z sigue siendo cuadrático, incluso después de aplicar x_i²=x_i. Para la suma con signo S(q)=Σ_x (-1)^q(x),
    Σ_{x,y} (-1)^q = 2(-1)^(R+LM).
El factor 2 es 3-1, los cuatro pares transformados. Repetimos hasta que el residual es afín. Después de d contracciones quedan f=n-2d variables. Si su parte lineal no es nula, S=0 por cancelación; si es constante c, S=(-1)^c 2^(d+f). El conteo de ceros es (2^n+S)/2.

La inversión de las transformaciones reconstruye una solución: se elige un bit libre o un producto transformado para corregir la paridad, y se revierten los cambios en orden inverso. El cálculo se basa en eliminación de matrices sobre GF(2), polinómico en n y L. No depende de muestras ni de recorrer 2^n asignaciones. Es álgebra clásica de formas cuadráticas/sumas de caracteres; se incorpora como ruta del motor, no se reivindica su descubrimiento histórico.

Para m ecuaciones cuadráticas independientes por combinación lineal de coeficientes, por ortogonalidad de caracteres,
    N(P)=2^(-m) Σ_{h∈GF(2)^m} S(Σ_j h_j p_j).
La suma interna es cuadrática y usa el método anterior. La complejidad incluye 2^m y una parte polinómica. Si m=O(log(n+L)), es polinómica. La construcción de testigo por autorreducción necesita hasta n+1 conteos condicionados; estos siguen siendo cuadráticos. No confundir con resolver arbitrariamente muchos polinomios cuadráticos, que es una clase general capaz de representar SAT.

Ejemplo denso: q=x^T A y + 1, con A invertible de k×k sobre GF(2), n=2k. Para x=0 no hay solución; para cada x≠0, exactamente 2^(k-1) vectores y cumplen la ecuación. Conteo independiente: (2^k-1)2^(k-1). Si el orden fija primero todo x, hay 2^k-1 lenguajes no vacíos distintos (funcionales lineales no nulos distintos definen hiperplanos afines diferentes). Esto no es una cota inferior para cualquier otro orden o representación. Para k=1024 el conteo y un testigo se obtuvieron en 0,410496 s, 1024 contracciones, sin recorrer dichos lenguajes.

## 4. Corte certificado de grado

Sea C un subconjunto de k variables tal que, para cada monomio original M, |M\C|≤2. Enumerando sólo las 2^k asignaciones de C se obtienen sistemas cuadráticos en las otras variables. Se suman sus conteos (ramas disjuntas), y se reconstruye un testigo de una rama positiva. Sea r la máxima cantidad de ecuaciones linealmente independientes por coeficientes luego de la restricción. El costo es 2^(k+r) poly(n,L), incluyendo autorreducción cuando haga falta. La selección voraz del corte es una heurística, pero el certificado se comprueba explícitamente antes de usarlo. Si k+r=O(log(n+L)), tenemos otra condición suficiente para un algoritmo polinómico. Si el corte no existe bajo ese límite, no se concluye que el problema sea insoluble ni difícil bajo otras representaciones.

## 5. Selección y combinación

motor10.py combina normalización/algebra funcional de V9, pares cuadráticos, caracteres para pocas ecuaciones, corte de grado, cocientes residuales ordenados y backend de V9. Se aplican reducciones exactas; la política de orden y presupuesto es heurística, no se entrena con ejemplos. El tiempo límite no es un reloj estricto: algunos pasos indivisibles pueden excederlo. Budget significa desconocido, no contradicción ni ausencia de solución. Las rutas devuelven conteo y testigo verificado cuando terminan. Se mide el tiempo de las consultas preparadas separadamente del preprocesamiento y de la verificación.

## 6. Evidencia reproducible

- Cociente: 576 problemas, 2496 diagramas, 45312 consultas con conteo/testigo y comprobación independiente de minimalidad por capa. 19 controles binarios heredados de V7 adicionales.
- Escala: 34 casos exactos, hasta 16384 variables; 72 consultas con un pin. Cadenas/ciclos: 4/8 categorías máximas. Cuadrícula de 8 filas (256 variables): 512 categorías crudas. Cuadráticas simétricas completas n=512 y cúbicas simétricas completas n=96: 4 categorías. En estas últimas, el ANF simétrico elemental de grado d depende de C(peso,d) módulo 2, para d=2,3 basta peso módulo 4: se compara con el conteo independiente por pesos.
- Álgebra cuadrática: 2048 formas de 4 variables y 240 sistemas aleatorios pequeños contrastados por enumeración; 13 experimentos de escala (distinguir conteo solo y conteo más testigo).
- Corte: 240 sistemas pequeños contrastados por fuerza bruta y 7 casos cúbicos densos con fórmulas de conteo independientes. n=513 con corte 1, ~0,077 s; n=514 corte 2, ~0,263 s. Caso n=260 corte 4: ~0,324 s.
- Motor integrado final: 369 controles (350 aleatorios + 19 heredados). Rutas: 158 corte, 73 cociente, 67 contradicción, 31 caracteres, 17 pares, 16 álgebra+cociente, 4 libres, 2 álgebra+corte, 1 álgebra+libre.
- Consultas preparadas: 100 consultas sobre cadenas, 20 por tamaño, contrastadas con recurrencia independiente. En n=16384: compilación ~0,564 s y preparación adicional ~0,00566 s; 6 clases de transición y 162 entradas. Decisión+testigo preparado mediana 3,369 ms vs método no preparado 35,506 ms y verificación directa especializada 0,603 ms. Razón mediana por consulta ~5,57 respecto a verificar; mejora de medianas ~10,54 frente al resolver ordinario. Conteo exacto es otra tarea, ~67,5 ms mediana. No se oculta el costo inicial ni se extrapola a problemas arbitrarios.
- Multiplicación sintética: una muestra por longitud de factor, 3–10 bits, extremos primos del intervalo. Circuitos con 52–521 variables, conteo y producto comprobados independientemente. 3–9 bits resueltos; 10 bits no terminó dentro de 5 s. No es una evaluación sobre claves reales, no prueba factorización polinómica ni aproxima longitudes criptográficas. Los productos son muy pequeños y existen métodos específicos mucho más eficientes para ellos.

Los resultados, incluidos los límites, están en JSON y logs. Los tiempos son mediciones puntuales de esta máquina, no garantías.

## 7. Relación formal con la hipótesis de conocimiento

La idea de conocimiento previo puede traducirse a una representación K(P) y un algoritmo de consulta Q(K(P), pistas). Hay que contabilizar construcción, tamaño, acceso y consulta, además de la codificación de la instancia. Un catálogo enorme, aun con una consulta rápida, no demuestra P=NP. Si K depende sólo del tamaño y tiene tamaño polinómico, puede relacionarse con algoritmos con consejo no uniforme; si es construible uniformemente en tiempo polinómico a partir de la instancia y permite consultas/resolución polinómicas para SAT arbitrario, entonces sí implicaría P=NP.

En V10 se comprueban condiciones suficientes alternativas: rango residual bajo, pocas ecuaciones cuadráticas, o corte de grado pequeño. No se ha demostrado que cualquier sistema tenga al menos una de ellas, ni que cualquier método de compresión deba obedecer sus límites. La investigación lógica siguiente es una representación que combine transformaciones de coordenadas y cocientes, con un certificado polinómico de su costo; medir cuándo los sistemas arbitrarios carecen de estructura reconocible y no confundir un fracaso del motor con una cota inferior universal.

Referencias de métodos establecidos:
- R. E. Bryant (1986), Graph-Based Algorithms for Boolean Function Manipulation, IEEE Transactions on Computers, doi:10.1109/TC.1986.1676819.
- C. Carlet, Boolean Functions for Cryptography and Coding Theory, Cambridge University Press (2021), secciones sobre formas cuadráticas y transformada de Walsh.
