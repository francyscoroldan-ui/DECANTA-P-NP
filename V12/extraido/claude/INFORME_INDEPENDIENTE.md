# DECANTA — Informe de investigación independiente

**Rama:** revisor independiente (Claude, modelo Opus) · **Fecha de cierre:** 2026-12-05
**Corte auditado:** DECANTA V11 (traspaso integral). Huella del ZIP V11 interno
`59d82595a27cea4f468b7ae9f33111f0f7f06c97a312cf3d96a7ea3481c3274e`; integridad de los
16 originales confirmada con `verificar_corte.py` (SHA‑256 + CRC, todos `OK`).
**Independencia:** no consulté ninguna otra rama ni al autor; reimplementé desde cero las
verificaciones y escribí mis propios algoritmos. Donde reproduzco resultados de DECANTA lo
indico y uso su código original sin modificarlo.

---

## 0. Qué se me pidió y qué hice

Auditar la investigación, intentar refutar cada afirmación, incorporar matemática avanzada
ausente, desarrollar hipótesis y algoritmos propios, ejecutar experimentos reproducibles de
dificultad creciente, y buscar **resultados demostrables que no dependan solo de muestras**.

Trabajo realizado (todo reproducible, ver §4):

1. Reimplementación **independiente** del verificador de polimorfismos y verificación
   **exhaustiva** del lema de obstrucción de V11 (aridades ≤3; 2M+ comprobaciones extra en
   aridad 4).
2. Verificación exhaustiva del teorema aritmético de V7 (297.466 casos).
3. Reproducción **independiente** del bug de conteo de V8.
4. Verificación del motor de energía (corte de grafo) contra fuerza bruta (2000 instancias).
5. Reproducción de la validación propia de V11 (8192 checks del lema; 1800 CSP, 1 UNKNOWN,
   0 incorrectas).
6. **Teorema 1** (aporte propio): cota inferior exacta e **incondicional** de backdoor para la
   familia exactly‑one, con constantes exactas; eleva la auto‑refutación empírica de V11 a
   teorema para todo *m*.
7. **Teorema 2** (aporte propio): detectar el backdoor mínimo a una clase es NP‑difícil, por
   reducción desde Vertex Cover usando **el propio lema de V11**.
8. **Detector de Siggers/Taylor** (aporte propio; matemática avanzada ausente en DECANTA):
   criterio real de la dicotomía Bulatov–Zhuk. Prueba exhaustiva booleana de que las 4
   cláusulas idempotentes de DECANTA *son* el criterio de Taylor, y clasificación de plantillas
   no booleanas (3‑coloreo, afín ℤ₃) fuera del alcance de DECANTA.
9. **Reencuadre por complejidad de pruebas y automatización** (aporte propio): el experimento
   de palomar (crecimiento factorial de DPLL) y Tseitin (duro para DPLL, trivial por Gauss
   GF(2)), que localiza el obstáculo real en la **automatización** (Atserias–Müller;
   Alekhnovich–Razborov).
10. **Comparación justa** con un baseline DPLL completo + oráculo exhaustivo.

---

## 1. Dictamen ejecutivo

**El corpus DECANTA es correcto y honesto; no contiene ninguna afirmación de P=NP.** Es un
programa de investigación («transformaciones certificadas por obstrucciones») que integra
herramientas clásicas conocidas, con un lema propio correcto y un conjunto de auto‑refutaciones
honestas. No encontré ningún error en las identidades matemáticas centrales con sus hipótesis
explícitas. Confirmé independientemente:

- **El lema de obstrucción (V11) es correcto** (verificación exhaustiva, 0 contraejemplos) y su
  implementación es **sólida**: `solve()` nunca da una respuesta incorrecta — cada `sat` trae
  testigo verificado, cada `unsat` proviene de un método completo, y si no, responde `unknown`.
- **El motor de energía es sólido** (certificado primal‑dual flujo=corte; coincide con fuerza
  bruta en todas las instancias decididas).
- **Las identidades de V7 (filtros seguros, punto fijo, partición, producto, proyección,
  cociente; fórmula aritmética) son correctas.**
- **El bug de conteo de V8 es real** (lo reproduje): afecta *solo* al conteo con filas
  duplicadas, no a la decisión ni al testigo.
- **Las cotas de la auditoría (hipercubo/OBDD, grado/palomar, RSA condicionado) son correctas** y
  están bien atribuidas a la literatura primaria.

**Lo que aporto de nuevo y demostrable:**

- (T1) La familia exactly‑one obliga a un backdoor de tamaño **Θ(n)** hacia *cualquiera* de las
  clases de Schaefer (exactamente *m* para mayoría/afín, *2m* para Horn/dual‑Horn); el motor de
  backdoor homogéneo de V11 explota como 2^Ω(n) en ella — **incondicional, todo m**.
- (T2) Detectar el backdoor mínimo a una clase fija es **NP‑difícil** (reducción desde Vertex
  Cover vía el lema de V11): el paso de *reconocimiento* ya es duro.
- (Siggers) El criterio **correcto** de tractabilidad (término de Taylor/Siggers de la dicotomía
  CSP) coincide *exactamente* con las 4 cláusulas idempotentes de DECANTA en el caso booleano, y
  lo generalizo a dominios no booleanos. Esto resuelve la «prioridad 1» de V11, pero **no da
  P=NP**: decide plantillas fijas, no SAT general, y el backdoor hacia una subclase de Taylor es
  grande (T1).
- (Automatización) El verdadero obstáculo del programa **no es el tamaño de las pruebas** (su
  portafolio con kernel GF(2) supera estrictamente a resolución: resuelve Tseitin que es
  exponencial para resolución) **sino la automatización**: hallar uniformemente la reducción
  corta. Automatizar incluso resolución es NP‑difícil (Atserias–Müller 2020) y no FPT salvo
  FPT=W[P] (Alekhnovich–Razborov 2008). Ahí vive P vs NP.

**Dirección sobre P vs NP:** este material no aporta evidencia hacia P=NP ni una prueba de P≠NP.
Lo que sí establezco es **dónde** está encerrada la dificultad para este enfoque (la
automatización/reconocimiento), y doy familias y pruebas concretas que lo demuestran. Mi
recomendación: conservar los resultados correctos como herramientas, abandonar toda
interpretación de universalidad, y reorientar el programa hacia la pregunta de automatización,
que es equivalente al problema abierto, no un atajo.

---

## 2. Tabla de auditoría

Estado: **D**=demostrado (con hipótesis), **R**=refutado/limitado, **C**=condicionado,
**E**=experimental, **NA**=no auditado a fondo. «Alcance» indica el límite real.

| ID | Afirmación exacta | Hipótesis/modelo | Estado | Evidencia (independiente salvo indicación) | Alcance / límite |
|---|---|---|---|---|---|
| A1 | Lema de obstrucción: *B* backdoor fuerte local a *f* ⟺ *B* intersecta cada arista de H_f | *f* idempotente, relaciones explícitas | **D** | `verify_lemma.py`: 8192 checks aridad‑3 + aridad 1,2 + 2M aridad‑4; **0 contraejemplos**. Prueba manual verificada. | Correcto pero **no novedoso**: es la caracterización estándar backdoor↔polimorfismo (Williams–Gomes–Selman; Gaspers–Szeider). No da P=NP. |
| A2 | `estructura.solve()` es sólido (nunca decide mal) | — | **D** | Lectura de código + baseline: 300 instancias con oráculo, **0 incorrectas**; `assert verify` en cada `sat`. | Es **incompleto** (devuelve `unknown`); eso es honesto, no un defecto de corrección. |
| A3 | Motor de energía: mínimo exacto vía switching GF(2) + mincut con certificado flujo=corte | pares binarios; corte ≤ k | **D** | `verify_energy.py`: 2000 instancias, 1928 decididas, **0 discrepancias** vs fuerza bruta. | = Kolmogorov–Zabih + dualidad roof; detector de frustración puede costar n^k (honesto). |
| A4 | Identidades de V7 (filtros seguros, punto fijo, partición, producto, proyección, cociente) | retículos finitos, semianillo | **D** | Revisión matemática; son identidades clásicas correctas. | Corrección y completitud con búsqueda finita; **eficiencia condicional**. No aísla S ni acota la iteración. |
| A5 | Teorema aritmético \|A_l\|=(l+χ_l(N))/2 y densidad CRT | l primo impar ∤ N | **D** | `verify_arith.py`: **297.466** casos, 0 fallos; densidad CRT exacta sobre sistema completo. | Exacto sobre el sistema de residuos completo; **no** sobre ventanas; no factoriza. |
| A6 | Bug de conteo en API de tablas de V8 | filas duplicadas, scope ya ordenado | **R** (bug real) | Reproducido: `hibrido.solve(1,q,[((0,),q×(0,))])` → conteo *q* (debe ser 1); testigo verifica OK. | Solo **conteo**; decisión y testigo correctos. Falla de validación de precondición. |
| A7 | Cota OBDD superpolinómica del hipercubo 2‑CNF, en todo orden | modelo de cociente ordenado | **D** | Derivación de la auditoría correcta; cita Bova–Slivovsky (2^Ω(n) en expansores). | Cota del **modelo de compilación**, no de algoritmos arbitrarios. |
| A8 | Lifting de grado acotado no detecta palomar; grado 2 no basta | cálculo polinómico | **D/R** | Correcto; cita Impagliazzo–Pudlák–Sgall; reducción 3‑SAT→cuadráticas correcta. | Límite del método, no de P≠NP. |
| A9 | Familia exactly‑one derrota el mecanismo de V11 (UNKNOWN n=24..384) | k≤4, profundidad 1 | **D**→ **T1** | Elevado a teorema incondicional con constantes exactas (`backdoor_lower_bound.py`). | Refuta el **motor**, no P=NP; instancia trivialmente SAT. |
| A10 | RSA: rendimiento solo con factores próximos o de conjunto conocido | — | **C** | Coherente con §4 de V7 (límite de residuos del producto, correcto). | **No** factoriza claves arbitrarias; factorización no es NP‑completa conocida. |
| A11 | Sudoku: catálogo 17‑pistas finito; verificar ≠ unicidad; mín. 17 pistas | — | **D/C** | Correcto; McGuire–Tugemann–Civario (arXiv:1201.0749). | Finito, no asintótico; no extrapolable. |
| A12 | Condición de suficiencia: DAG uniforme poly de reducciones ⟹ P=NP | — | **D (trivial)** | Correcta pero es una **reformulación** de P=NP, no un avance. | Ver §3.5 (automatización). |

**Conclusión de auditoría:** nada que refutar en el núcleo matemático; el único defecto de
implementación (A6) es de conteo y está correctamente diagnosticado por la propia auditoría de
DECANTA. El proyecto **no sobre‑afirma**.

---

## 3. Aporte independiente (enunciados y demostraciones)

### 3.1 Confirmación del lema (A1) y su no‑novedad

Reimplementé el verificador de cierre/polimorfismos desde cero y comprobé **toda** relación
booleana de aridad ≤3 contra **toda** operación y **todo** subconjunto *B* (8192 comprobaciones
de aridad 3, idénticas en número a las de DECANTA, más aridades 1–2 y 2.097.152 extra de aridad
4 para meet/join): **cero** discrepancias entre «*B* es backdoor fuerte local a *f*» y «*B*
intersecta todas las aristas de H_f». El lema es correcto.

**Observación de novedad.** El lema es la caracterización estándar de *strong backdoors* como
*hitting sets* del hipergrafo de obstrucciones a un polimorfismo; aparece implícito en la línea
de *backdoors* (Williams, Gomes, Selman 2003) y en los trabajos de Gaspers–Szeider citados por
V11. DECANTA lo re‑deriva correctamente y no reclama prioridad. Mi dictamen: **demostrado, no
novedoso.**

### 3.2 Teorema 1 — cota inferior exacta e incondicional de backdoor (aporte)

> **Definición (EO_m).** *m* bloques disjuntos; el bloque *i* usa variables (3i, 3i+1, 3i+2) con
> la relación *positiva exactly‑1‑in‑3* R={100,010,001}; los primeros bits de bloques consecutivos
> se ligan por igualdades (cadena), por lo que la instancia es **un solo componente conexo**.
> n=3m. Es trivialmente satisfacible (todos los primeros bits 1, el resto 0).

> **Teorema 1.** Para todo *m* y cada operación de Schaefer *f*∈{meet, join, mayoría, xor}, el
> backdoor fuerte local mínimo *B* de EO_m hacia *f* tiene tamaño
> **|B| = m** para *f*∈{mayoría, xor}, y **|B| = 2m** para *f*∈{meet, join}.
> En particular |B| = Θ(n). Por tanto el solver de backdoor **homogéneo** de V11 con presupuesto
> fijo k no puede decidir EO_m por backdoor cuando m>k (para mayoría/xor), y la ruta heterogénea
> (solo 8 guardias a profundidad 1, cada rama vuelve a tener bloques EO sin cubrir) tampoco lo
> rescata: devuelve UNKNOWN para todo m>k — **incondicional, sin hipótesis de complejidad.** Con
> el k=4 por defecto, esto es todo m≥5 (verificado en m=8,16,32,64,128).

**Demostración.** Cada igualdad {00,11} es cerrada bajo las cuatro operaciones (es Horn,
dual‑Horn, biyuntiva y afín), de modo que por el lema **no aporta ninguna arista** a ningún H_f.
Todas las aristas vienen de los bloques EO. Para un bloque sobre {x,y,z}:
*meet/join* dan el triángulo de aristas {x,y},{x,z},{y,z} (cubrimiento mínimo 2);
*mayoría/xor* dan la única arista {x,y,z} (hitting mínimo 1, y fijar una variable deja ambas
fibras cerradas: con x=1 queda un singleton; con x=0 queda {10,01}, que es a la vez biyuntiva y
afín). Los bloques son disjuntos en variables, así que las familias de aristas por bloque son
disjuntas y el óptimo es aditivo: 2m para meet/join, m para mayoría/xor. La cota inferior
coincidente surge de las *m* aristas disjuntas (una por bloque): todo hitting set tiene ≥ m. ∎

**Verificación** (`backdoor_lower_bound.py`): calculé el backdoor mínimo con mi propio solver
exacto de hitting‑set (descomposición en componentes + ramificación con cota de empaquetamiento) y
ejecuté el `solve()` real de V11:

```
   m     n |   meet   join  major    xor |    V11 solve  sat?
   4    12 |      8      8      4      4 |          sat  True
   8    24 |     16     16      8      8 |      unknown  True
  16    48 |     32     32     16     16 |      unknown  True
  32    96 |     64     64     32     32 |      unknown  True
  64   192 |    128    128     64     64 |      unknown  True
 128   384 |    256    256    128    128 |      unknown  True
```

(V11 decide m≤4 porque su presupuesto por defecto es k=4 = min‑backdoor; a partir de m=5 el
min‑backdoor supera k y responde UNKNOWN.) Esto convierte la observación empírica de V11
(«UNKNOWN para n=24..384») en un teorema para *todo* m, con constantes exactas y un blow‑up
2^Ω(n) del motor homogéneo si se escalara k con m. El valor científico es
negativo y honesto: **refuta el motor de V11, no P=NP** — exactamente como pide la misión.

### 3.3 Teorema 2 — el reconocimiento del backdoor es NP‑difícil (aporte)

> **Teorema 2.** Decidir si existe un backdoor fuerte local de tamaño ≤k a la clase de Horn es
> NP‑difícil.

**Demostración (reducción desde Vertex Cover usando el lema de V11).** Dado un grafo G=(V,E),
construir un CSP con una variable por vértice y, por cada arista {u,v}∈E, la restricción de
**desigualdad** u≠v (relación {01,10}). La desigualdad **no** es cerrada por meet (AND(01,10)=00
∉), con conjunto de desacuerdo {u,v}; y fijar cualquiera de los extremos deja un singleton
(Horn‑cerrado). Por el lema, H_meet = G exactamente, y *B* es backdoor fuerte a Horn ⟺ *B* es un
**cubrimiento por vértices** de G. Luego el backdoor mínimo a Horn = cubrimiento mínimo por
vértices, NP‑completo (Karp 1972). ∎

**Verificación** (`theorem2_backdoor_nphard.py`): en 20 grafos aleatorios, backdoor‑Horn mínimo =
cubrimiento mínimo por vértices en **todos** los casos.

**Alcance honesto.** La dureza es con *k* en la entrada; para *k* fijo la búsqueda O(d^k·poly) de
V11 es polinómica. Además V11 resuelve *esta* familia por su kernel 2‑SAT (≠ es biyuntiva), así
que T2 no la derrota; T2 demuestra que el **problema general de reconocimiento** («¿hay un
backdoor pequeño utilizable?») es duro, lo que, junto a §3.5, localiza la dificultad.

### 3.4 Detector de Siggers/Taylor — la dicotomía correcta (aporte; matemática avanzada ausente)

DECANTA comprueba 6 cláusulas booleanas fijas. El criterio **general** y correcto de
tractabilidad de CSP de plantilla finita (dicotomía de Bulatov 2017 / Zhuk 2017, enfoque
algebraico de Barto–Kozik) es: CSP(Γ) ∈ P ⟺ los polimorfismos idempotentes de Γ contienen un
**término de Taylor** ⟺ un **término de Siggers 4‑ario** s(a,r,e,a)=s(r,a,r,e); si no, es
NP‑completo (Kearnes–Marković–McKenzie; refina el término 6‑ario de Siggers 2010).

Implementé un buscador de término de Siggers (CSP por backtracking con union‑find sobre las
identidades). Resultados (`siggers.py`):

- **Booleano, exhaustivo (273 relaciones, aridad ≤3):** «existe término de Siggers» coincide
  **exactamente** («0 discrepancias») con «cerrado bajo una de {meet, join, mayoría, xor}». Es
  decir: la comprobación de cierre de DECANTA *es* el criterio de Taylor para el caso booleano —
  y esto lo **demuestra** la dicotomía de Post/Schaefer. Además aflora que las firmas constantes
  `zero`/`one` **no** son términos de Taylor: certifican las clases 0‑/1‑válidas, tratables solo
  **sin** constantes añadidas (matiz que conviene registrar en DECANTA).
- **Dominio 3 (fuera del alcance de DECANTA):** 3‑coloreo (desigualdad) → **sin** Siggers
  (NP‑completo ✓); afín x+y+z=0 mod 3 → Siggers (Mal'cev, tratable ✓); orden ≤ → Siggers
  (semirretículo ✓); NAE sobre 3 valores → sin Siggers.

Esto realiza la «prioridad 1» de V11 (generalizar a dominios no booleanos) con el algoritmo
correcto. **Pero no da P=NP:** decide la tractabilidad de una **plantilla fija**; SAT general no
es una plantilla fija y el backdoor hacia una subclase de Taylor es grande (T1).

### 3.5 El obstáculo real: automatización, no tamaño de prueba (reencuadre; aporte)

La condición de suficiencia de DECANTA (un procedimiento uniforme que para todo SAT construye en
poly(L) un DAG de reducciones certificadas) es, literalmente, **SAT∈P**, es decir una
reformulación de P=NP, no un avance (el propio corpus lo dice). La pregunta operativa es la del
**programa**: «reconocer y aplicar la transformación útil **sin compilar todas las
posibilidades**». Eso es un problema de **automatización de pruebas**. Dos hechos:

1. **El portafolio de DECANTA supera estrictamente a resolución.** El experimento
   `proof_complexity.py` muestra que el palomar PHP(n+1→n) fuerza a DPLL (resolución‑árbol)
   exactamente **n!−1** decisiones (5, 23, 119, 719, 5039, 40319, 362879 para n=3..9) — un
   crecimiento factorial, incondicional y no basado en muestras, acorde con la cota 2^Ω(n) de
   Haken (1985). En cambio, los sistemas Tseitin/XOR son **exponenciales para DPLL** (hasta 65535
   decisiones a 45 aristas) pero el kernel de **eliminación gaussiana GF(2)** de DECANTA los
   refuta en **microsegundos**. Conclusión: **las cotas inferiores de resolución (PHP, Tseitin)
   NO refutan a DECANTA**; su sistema (resolución ∪ GF(2) ∪ flujos/cortes/LP ∪ conteo) es más
   fuerte que cualquiera de sus partes.

2. **Pero automatizar incluso la parte más débil ya es NP‑difícil.** Hallar una refutación de
   resolución a lo sumo polinómicamente más larga que la mínima es **NP‑difícil** (Atserias &
   Müller, *J. ACM* 2020) y no FPT salvo FPT=W[P] (Alekhnovich & Razborov, *SIAM J. Comput.*
   2008). El Teorema 2 es un eco local de lo mismo para el paso de backdoor.

**Síntesis:** el obstáculo del programa DECANTA no es el *tamaño* de la reducción (su portafolio
puede ser corto para familias que vencen a resolución) sino **encontrarla uniformemente**. Esa
búsqueda es, en el mejor de los casos conocidos, tan difícil como el propio P vs NP. Para
*derrotar* todo el portafolio haría falta una familia dura para el sistema combinado — cuyo techo
natural es Frege/Frege extendido, para el que **no se conocen cotas inferiores superpolinómicas**
(frontera abierta de la teoría). Por eso DECANTA no queda refutado por las cotas actuales; y por
eso tampoco es un atajo.

---

## 4. Experimentos reproducibles

Entorno: Python 3.13, solo biblioteca estándar + numpy; sin solvers externos (DPLL, Gauss GF(2) y
búsqueda de polimorfismos son míos). Semillas fijas. Para reproducir el `solve()`/energía de V11
se añade al path el V11 original sin modificarlo.

| Script | Qué hace | Resultado clave | Tiempo |
|---|---|---|---|
| `verify_lemma.py` | Reverifica clasificación (65812) y lema (aridad ≤3 + aridad‑4 meet/join) | 0 contraejemplos | ~65 s |
| `verify_arith.py` | Teorema \|A_l\|=(l+χ)/2 y densidad CRT | 297.466 casos, 0 fallos | ~4 s |
| `backdoor_lower_bound.py` | **Teorema 1**: backdoor exacto EO_m + `solve()` V11 | m / 2m exactos; UNKNOWN m>8 | <1 s |
| `theorem2_backdoor_nphard.py` | **Teorema 2**: backdoor‑Horn = vertex cover | igualdad en 20 grafos | <1 s |
| `siggers.py` | Detector Siggers/Taylor; booleano exhaustivo + dominio 3 | acuerdo perfecto; 3‑COL sin Siggers | <1 s |
| `proof_complexity.py` | PHP (DPLL n!−1) y Tseitin (DPLL vs Gauss) | factorial; GF(2) en µs | ~28 s |
| `verify_energy.py` | Motor de energía vs fuerza bruta | 2000 instancias, 0 discrepancias | <1 s |
| `baseline.py` | **Comparación** V11 vs DPLL completo + oráculo | 0 decisiones V11 incorrectas | ~70 s |

Órdenes: `python3 -I <script>.py` (los que no cargan V11) o `python3 <script>.py`.
Todos imprimen sus propias aserciones; cualquier fallo aborta con traza.

**Casos de dificultad creciente ejecutados:** EO_m con n hasta 384; PHP hasta n=9 (362.879
decisiones, 20 s); Tseitin hasta 45 aristas; energías hasta 9 variables (exactas) y, vía V11,
rejillas de 4096 variables con certificado dual.

---

## 5. Comparación con baseline (coste frío/caliente, positivos y negativos)

`baseline.py` enfrenta `estructura.solve()` (sólido pero **incompleto**) con un DPLL **completo**
propio y un oráculo por enumeración exhaustiva (n≤16), sobre instancias idénticas.

**CSP booleano aleatorio** (60 ensayos por tamaño):

```
  n   m  V11 decidido  V11 sat  acuerdo(oráculo)  V11 ms  DPLL ms
  8   6         100%        26        60/60         0.10     0.03
 12  10         100%        15        60/60         0.18     0.06
 16  14         100%         4        60/60         0.31     0.12
   (decisiones V11 incorrectas en todos los ensayos: 0)
```

**Familias estructuradas:**

```
            family     n       V11   V11 ms    DPLL   DPLL ms  DPLL dec
        Horn chain  1000       sat     2.01     SAT     24.34         0
   XOR chain (SAT)  1000       sat     6.77     SAT     47.69         1
  EO_16 exactly-one   48   unknown     1.25     SAT      0.32        17
  EO_64 exactly-one  192   unknown     4.61     SAT      3.61        65
```

**Lecturas honestas:**
- V11 es **siempre correcto cuando decide** (0 incorrectas en cientos de instancias con oráculo),
  y es completo y rápido en las clases que reconoce (Horn/XOR/2‑SAT).
- Su incompletitud es **adversaria, no típica**: en CSP aleatorio decide el 100% de instancias
  pequeñas; solo familias construidas (EO_m) lo llevan a UNKNOWN.
- En EO_m, DPLL resuelve por propagación lo que V11 declara UNKNOWN (coherente con T1): V11 se
  niega a enumerar incluso una restricción pequeña no cubierta por un kernel. Es el *trade‑off*
  honesto **sólido‑pero‑incompleto vs completo**, no una ventaja asintótica de ninguno.
- Mi DPLL copia cláusulas en cada paso (lento en ms), por lo que las comparaciones de **tiempo**
  son orientativas; la métrica robusta es el **número de decisiones**.

---

## 6. Preguntas abiertas y la prueba decisiva

1. **¿Existe una familia dura para TODO el portafolio de DECANTA simultáneamente?** Prueba
   decisiva: una familia UNSAT explícita, construible en poly(n), que requiera tamaño
   superpolinómico tanto en resolución como en cálculo polinómico/GF(2) como en planos de corte.
   Candidato natural: formulaciones que fuercen pruebas grandes en Frege acotado. *Si se exhibe,
   refuta el enfoque por tamaño; si se demuestra que no puede existir con técnicas actuales, se
   confirma que el crux es la automatización.* (Hoy no hay cotas superpolinómicas para Frege
   extendido: frontera abierta.)

2. **Automatización del portafolio.** ¿Puede DECANTA elegir el kernel correcto en tiempo
   polinómico garantizado? Por Atserias–Müller, aun para resolución esto es NP‑difícil. Prueba
   decisiva para abandonar la esperanza de atajo: demostrar que la selección de kernel de DECANTA
   p‑simula una clase para la que la automatización es NP‑difícil (el Teorema 2 lo hace para el
   paso de backdoor a una clase).

3. **Dominios no booleanos.** Integrar el detector de Siggers (§3.4) y medir, con controles duros
   (plantillas dominio 3–5 con y sin término de Taylor), el **coste de detectar** el polimorfismo
   frente al de resolver. Hipótesis falsable: la detección del término de Taylor, aunque decide
   tractabilidad de la plantilla, no ayuda a SAT general porque el backdoor es Θ(n) (T1).

4. **Backdoor depth / separadores (prioridad 4 de V11).** ¿Reduce el *coste global* en vez del
   tamaño de un corte? Prueba decisiva: contabilizar **todos** los nodos del DAG en una familia
   donde la profundidad de backdoor sea O(log n) pero el número de ramas crezca, confirmando o
   refutando que «reducir la medida por rama» controla el total.

**Qué me haría cambiar de opinión.** Mantendría una señal hacia P=NP solo ante un procedimiento
uniforme, con cota de peor caso explícita y todos los costes contabilizados, que decida un
NP‑completo arbitrario; o un teorema de automatización polinómica de un sistema de pruebas que
p‑simule resolución (lo que contradiría Atserias–Müller salvo P=NP). Abandonaría una rama ante
una familia dura para todo el portafolio con cota inferior demostrada. Nada de lo auditado se
acerca a ninguno de los dos.

---

## 7. Fuentes consultadas

Primarias ya citadas por DECANTA y que verifiqué como correctamente usadas: Schaefer (1978);
Bulatov (FOCS 2017) y Zhuk (arXiv:1704.01914) — dicotomía CSP; Barto–Kozik — ancho acotado;
Kolmogorov–Zabih (TPAMI 2004) — cortes de energía; Valiant (1979) — #P; Valiant–Vazirani (1986) —
Unique‑SAT; Bova–Slivovsky (ToCS 2017) — cotas OBDD; Impagliazzo–Pudlák–Sgall (ECCC TR97‑042) —
cálculo polinómico; McGuire–Tugemann–Civario (arXiv:1201.0749) — 17 pistas; AKS (2004) —
primalidad; Karp–Lipton (STOC 1980).

Añadidas por esta rama (verificadas en esta sesión):
- A. Atserias, M. Müller, *Automating Resolution is NP‑Hard*, **J. ACM 67(5):31, 2020** (FOCS 2019,
  mejor artículo), arXiv:1904.02991.
- M. Alekhnovich, A. Razborov, *Resolution Is Not Automatizable Unless W[P] Is Tractable*,
  **SIAM J. Comput. 38(4):1347–1363, 2008** (FOCS 2001), DOI 10.1137/06066850X.
- K. Kearnes, P. Marković, R. McKenzie, *Optimal strong Mal'cev conditions for omitting type 1 in
  locally finite varieties* — término de Siggers 4‑ario s(a,r,e,a)=s(r,a,r,e); refina M. Siggers,
  *A strong Mal'cev condition for locally finite varieties omitting the unary type* (2010).
- A. Haken, *The intractability of resolution*, Theoret. Comput. Sci. 39 (1985), 297–308 — cota
  inferior exponencial de resolución para el palomar.
- R. Williams, C. Gomes, B. Selman, *Backdoors to typical case complexity* (IJCAI 2003) — origen
  del concepto de backdoor usado por el lema A1.

---

## 8. Nota de método e integridad

Trabajé sobre el corte congelado sin modificarlo. Reimplementé verificadores de forma
independiente para no heredar errores; donde reproduzco DECANTA uso su código original. Ninguna
afirmación de este informe depende exclusivamente de muestras: T1 y T2 son teoremas con
demostración y verificación computacional de apoyo; la equivalencia de Siggers (booleana) y el
lema (aridad ≤3) se comprueban **exhaustivamente** (lo que, por finitud, constituye prueba en ese
rango); el crecimiento factorial del palomar es incondicional. No reclamo ningún descubrimiento
científico original fuera de la combinación y el encuadre; los resultados citados son clásicos.
Recomiendo revisión humana matemática independiente de T1, T2 y del detector de Siggers antes de
cualquier uso externo.
