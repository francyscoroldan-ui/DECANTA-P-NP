# DECANTA — Informe de la segunda ronda de auditoría independiente (R02)

**Auditor:** investigador independiente (Claude, Opus 4.8), sin colaboración con otras ramas R02.
**Programa:** DECANTA P vs NP, iniciado por José Francisco Roldán.
**Fecha de cierre del corte:** 2026-12-05.
**Alcance:** auditar V12 (integración de V11 + siete investigaciones), intentar refutar sus
afirmaciones, reproducir con oráculo independiente, desarrollar al menos un resultado
matemático falsable más general, construir un banco adversarial y entregar la rama congelada.

## 0. Congelación del corte V12 (SHA-256)

- Archivo de entrega V12 (`DECANTA_V12_INTEGRO_SIN_ZIP.txt`, JSON con 61 archivos):
  `sha256 = 17d2ed6569edcd140fbb47168e1bb41e0b6dc1bba03139ffeb1f4666ef8cde30`
- SHA-256 del ZIP compacto original **declarado dentro** del corte:
  `294ea909ede02d5d94f2c55b1fa5fbf65b6737aa50ce9647661a703b6f8bff65` (coincide con la misión).
- Manifiesto interno de V12 (`MANIFIESTO_SHA256.txt`): **60/60 archivos OK** al extraer.

Esta rama R02 se congela aparte, con su propio `MANIFIESTO_SHA256.txt`. **No se modificó
ninguna fuente original**: toda verificación se hizo con oráculos y parches separados.

## 1. Veredicto (resumen ejecutivo)

1. **V12 es honesto y, en todo lo que la misión marcó "especialmente", correcto.** Sobre
   >21.000 instancias adversariales con oráculos independientes (fuerza bruta/enumeración),
   **0 contraejemplos** a §1 (biyección del cociente y preservación de multiplicidades), §2
   (Horn renombrable semántico y sintáctico), §4 (módulo compuesto / SNF) y §5 (OCT por
   compresión iterativa). V12 **no afirma P = NP** y mantiene separados decisión y conteo.
2. **El bug de V8 (filas duplicadas) se reprodujo y se cuantificó.** Sobre la fuente original:
   22,5 % de inestabilidad (recuentos mal + `AssertionError`). El parche `v8_patch` lo corrige
   en el 100 % de 1500 casos. Es un defecto real, correctamente acotado por la auditoría de
   las siete ramas.
3. **Autoauditoría honesta:** las dos correcciones que los integradores hicieron a *mi propio*
   código de la Ronda 1 (`siggers.py`, `proof_complexity.py`) corresponden a **bugs reales**
   en entradas degeneradas (relación vacía / cláusula vacía). No afectan mis resultados de R01,
   pero existían. Lo reconozco.
4. **Contribución original (más general que los ejemplos ya resueltos):** un **certificado
   UNSAT portátil, racional-exacto, verificable en tiempo lineal e independiente del kernel**
   (lema de Farkas sobre la relajación LP + cortes AMO). **Decide el palomar para todo m>n**,
   incluidas las instancias que V12 devuelve como UNKNOWN, y viene con una **separación
   demostrada**: dónde la transformación falla (3-SAT, paridad/Tseitin) y qué medida controla
   el éxito. Esto llena el hueco que BASE_V12 §6 reconoce explícitamente.
5. **Ninguna de estas herramientas resuelve NP ni es universal.** Lo demuestro, no lo supongo.

## 2. Tabla de afirmaciones

Estados: **DEM** demostrado · **REF** refutado · **CON** condicionado · **EXP** experimental
(muestras, sin valor universal) · **UNK** no auditado/UNKNOWN.

| # | Afirmación | Estado | Evidencia |
|---|---|---|---|
| A1 | §1: el cociente de identidades es biyección que preserva SAT/UNSAT y **#SAT** | **DEM/EXP** | prueba de necesidad de las identidades + 4000 casos adversariales, 0 fallos (`audits/audit_quotient.py`) |
| A2 | §1: reconstrucción de testigo sin búsqueda (`lift`) | **DEM/EXP** | todo testigo reducido se eleva a solución válida; biyección exacta sobre el conjunto de soluciones |
| A3 | §2: `renamed_horn` reconoce Horn-renombrable semántico y decide | **DEM/EXP** | 3000 casos vs oráculo de renombrado global + SAT bruto, 0 fallos (`audits/audit_horn.py`) |
| A4 | §2: `rename_cnf` (sintáctico) reconoce y decide | **DEM/EXP** | 3000 casos, 0 fallos |
| A5 | §4: `#sol = q^n/|M|` y compatibilidad (SNF, q compuesto) | **DEM/EXP** | 3000 casos, q∈{2,3,4,5,6,8,9,12}, 0 fallos (`audits/audit_modular.py`) |
| A6 | §4: `width = |M_P ∩ M_F|` (2.º teorema de isomorfía) | **DEM/EXP** | 1144 casos compatibles, coincide con intersección por fuerza bruta |
| A7 | §5: OCT con signos por compresión iterativa es completo y correcto | **DEM/EXP** | 2500 grafos con signo, incluye 279 casos "no hay ≤k", 0 fallos (`audits/audit_occ.py`) |
| A8 | V8: filas duplicadas → recuentos mal **y** `AssertionError` | **DEM** | reproducido en fuente original; 22,5 % inestable en 1500 casos (`audits/audit_v8dup.py`) |
| A9 | V8: `v8_patch` corrige el defecto | **DEM/EXP** | 0/1500 errores tras el parche |
| A10 | Mi `siggers.py` R01 falla con relación vacía (IndexError) | **REF (contra mí)** | reproducido; corrección `correcciones_claude` es correcta |
| A11 | Mi `proof_complexity.py` R01 falla con cláusula vacía | **REF (contra mí)** | reproducido; corrección correcta |
| A12 | `resultados12.json` entregado por V12 es genuino | **DEM** | reejecución de `validar12.py`: bit-idéntico (salvo tiempos) |
| **B1** | **Soundness del certificado de Farkas** (y⇒UNSAT) | **DEM** | prueba (Thm 1) + 2500 CNF, 0 certificados sobre instancias SAT |
| **B2** | **El palomar PHP_{m,n} tiene certificado portátil, `yᵀb=m−n`** | **DEM** | prueba (Thm 2) + verificación exacta n=2..8 y m>n+1 |
| **B3** | **Separación: el LP base no puede con PHP (x=1/n factible)** | **DEM** | Thm 3a; punto factible exhibido n=2..7 |
| **B4** | **Separación: Farkas no puede con 3-SAT ni paridad (x=1/2 factible)** | **DEM** | Thm 3b/3c; K4-Tseitin y 40 3-SAT 4.267 |
| B5 | El certificado de Farkas resuelve NP / es universal | **REF (contra mí)** | B4 exhibe familias infinitas fuera del método |
| C1 | 3-CNF n=24,40,60 que V12 deja UNKNOWN son intrínsecamente difíciles | **UNK/REF** | el baseline DPLL reparado las concluye; es falta de presupuesto, no dureza probada |
| C2 | V12 ∪ (GF(2) de V12) ∪ (Farkas mío) decide todo coNP | **REF** | B4 + 3-SAT al umbral quedan fuera de ambos certificados cortos |

## 3. Metodología

Cada componente de V12 se probó contra un **oráculo independiente escrito por mí** (fuerza
bruta sobre 2^n o enumeración sobre Z_q^n, unión-find con paridad para balance de grafos,
etc.), **sin reutilizar la lógica de V12**. Importo el código de V12 solo para ejecutarlo; no
lo modifico. Semilla global y por script fijadas; entradas, resultados crudos y hashes
guardados. Las cifras finitas se reportan como **experimentales** (no demostración universal),
salvo cuando van acompañadas de una prueba (filas DEM).

## 4. Resultados por componente

### 4.1 §1 Cociente de identidades (`motor12.quotient`/`lift`)
Auditoría de línea: la extracción de identidades (columna de firma nula ⇒ constante;
firmas iguales ⇒ paridad fija) es **necesaria** —toda solución global restringida a un ámbito
es una fila de la relación—, el union-find con paridad detecta contradicciones correctamente, y
la sustitución es biyectiva. 4000 casos adversariales (relaciones vacías, llenas, de paridad,
columnas constantes): UNSAT exacto, #SAT preservado, testigos reconstruidos. **0 discrepancias.**

### 4.2 §2 Horn renombrable
`renamed_horn` reduce "¿existe renombrado global que haga toda relación cerrada bajo ∧?" a
2-SAT sobre bits de complementación vía implicados primos. Contra un oráculo que prueba los 2^n
renombrados globales: recono­cimiento **exacto** (sound + completo) y decisión correcta en 3000+
3000 casos (semántico y sintáctico). **0 discrepancias.**

### 4.3 §4 Módulo compuesto / SNF (`modular.py`)
`#sol = q^n/|M|` con |M| por forma normal de Smith; compatibilidad por `|col[H|b]| = |col H|`.
3000 casos con q compuesto incluidos: exacto. Además probé que el campo `width` es exactamente
`|M_P ∩ M_F|` (tamaño de interfaz entre bloques de columnas), consistente con el 2.º teorema de
isomorfía `|M_P||M_F|/|M_P+M_F|`. **0 discrepancias.** (Dependencia: `sympy` para SNF.)

### 4.4 §5 OCT con signos (`occ.py`)
Compresión iterativa (Reed–Smith–Vetta) para transversal de ciclos impares con signos. Contra
un oráculo de OCT mínimo (unión-find con paridad): **completo** (si existe borrado ≤k lo
encuentra) y **correcto** (si devuelve None, no existe). 2500 grafos, 279 con respuesta None.
**0 discrepancias.**

### 4.5 V8 (filas duplicadas) y autoauditoría
Detalle en `findings/FINDINGS_task8_v8_and_selfaudit.md`. Reproduje los dos `AssertionError`
exactos de AUDITORIA en la fuente original; cuantifiqué 22,5 % de inestabilidad; confirmé que
`v8_patch` corrige 1500/1500. Reproduje honestamente los dos bugs que los integradores
encontraron en mi código R01 (relación/cláusula vacías) y validé sus correcciones.

### 4.6 Reproducción de `validar12.py`
Corrió limpio (exit 0, todas sus aserciones internas pasan). El `resultados12.json` regenerado
es **bit-idéntico** al entregado (salvo campos de tiempo): sus cifras son reales, no inventadas.

## 5. Contribución original: certificado UNSAT portátil (Farkas)

Enunciados y pruebas completas en `contrib/CONTRIBUTION_farkas.md`. Resumen:

- **Definición.** Certificado = vector racional `y ≥ 0` con `yᵀA = 0`, `yᵀb > 0` para el sistema
  `Ax ≥ b` de la relajación LP de la CNF/CSP (más cortes AMO de "a lo sumo uno"). Se verifica en
  `O(nnz)` con aritmética racional exacta (`verify_farkas`), **sin conocer el solver** → portátil.
- **Thm 1 (correcto, incondicional).** Si existe `y`, el sistema es infactible sobre R y, por
  ser relajación válida, la CNF es UNSAT.
- **Thm 2 (palomar).** Para todo `m>n`, el LP cerrado con los cortes AMO agregados por agujero es
  infactible, con `y = 1` en los m axiomas de paloma y en los n cortes de agujero, `yᵀb = m−n`.
  Certificado de tamaño y verificación `O(mn)`. **Decide lo que V12 marca UNKNOWN** (h=5,6).
- **Thm 3 (separación, responde a la pregunta principal).**
  (a) el LP base de PHP es **factible** en `x=1/n` → no hay certificado sin los cortes AMO;
  (b) `x=1/2` satisface el LP-AMO de **toda** 3-SAT → el método es **impotente** en 3-SAT;
  (c) `x=1/2` satisface Tseitin 3-regular (carga impar, UNSAT) → el método **no toca paridad**,
  que sí decide la ruta GF(2) de V12. Los dos sistemas de certificados son **incomparables**.
- **Medida de control.** El método certifica UNSAT **sii** el LP-AMO es infactible; su poder
  proviene de cláusulas unitarias y **cliques AMO de tamaño ≥3** (donde `x=1/2` se viola); es
  ciego donde sobrevive un punto fraccionario (`x=1/2`, `x=1/n`). Es una medida **de la
  instancia**, no del esfuerzo: predice éxito/fracaso sin depender del orden de búsqueda ni del
  presupuesto de nodos — a diferencia de "UNKNOWN bajo tope".

**Prioridad:** no reclamo novedad del lema de Farkas (1902) ni del hecho de que el palomar
tiene pruebas de planos de corte polinómicas (Cook–Coullard–Turán 1987). La aportación es el
**objeto-certificado portátil exacto** y el **análisis de separación**. Bibliografía primaria en
`contrib/CONTRIBUTION_farkas.md`.

## 6. Banco adversarial y contabilidad de costos

`bank/adversarial_bank.py` → `bank/bank_results.json` (semilla 42673). 37 filas, **0
discrepancias** con los oráculos. Costos registrados por instancia: segundos de motor, nodos
recursivos, rutas, tiempo de verificación de testigo, filas y **bits** del certificado.

| Familia | Oráculo | Motor usado | Resultado | Nota de costo |
|---|---|---|---|---|
| 3-SAT ~4.267 (n=12..24) | SAT bruto (n≤20) | motor12 | decide (sat/unsat) | búsqueda; Farkas **condicionado** (x=1/2) |
| Tseitin 3-regular par/impar | SAT bruto | motor12 (GF2) | par=SAT, impar=UNSAT | ruta de paridad del cociente |
| Palomar h=3..6 | combinatorio (UNSAT) | motor12 **y** Farkas | motor12 **UNKNOWN en h=6**; Farkas cert para todos | Farkas O(h²), <13 ms |
| CSP ancho 4, pocas identidades | SAT bruto | motor12 | decide | el cociente no reduce → backdoor/búsqueda |
| EO encadenado (n=40,100,200) | construcción | motor12 (conteo) | SAT, conteo exacto | el cociente colapsa la construcción grande |
| No booleano q=3,4 | conteo bruto | V8 parcheado | conteo correcto | dominio>2 vía SNF/Frontier |
| Renombrado engañoso (n=6..14) | SAT bruto | `rename_cnf` | reconoce y decide | 2-SAT sobre bits de signo |

Contraste pedido (positiva estructurada / negativa estructurada / sin estructura sobre
presupuesto): **positiva** = EO encadenado (SAT, barato por cociente); **negativa** = palomar
(UNSAT, barato por Farkas, caro por resolución); **sin estructura** = 3-SAT al umbral y palomar
h=6 para motor12 → **UNKNOWN** honesto (no se confunde con UNSAT).

## 7. Pregunta principal (ítem 5)

*¿Qué transformaciones reducen el costo global de reconocimiento + búsqueda con garantías de
peor caso, cuándo fallan, y qué medida controla el total de nodos/operaciones?*

- **Cociente de identidades (§1):** reduce variables en ≤n pasadas poly; garantía de peor caso
  en **reconocimiento** (poly) pero **no** en búsqueda global (lo dice BASE_V12 §3, lo confirmo).
  Falla cuando no hay identidades de una sola relación (p. ej. CSP ancho): el tamaño del DAG no
  acota la dificultad de encontrar testigo.
- **GF(2) / afín:** decide paridad (Tseitin) en tiempo poly (eliminación gaussiana); falla en
  palomar (no es lenguaje afín).
- **Farkas/LP + AMO (mi aporte):** decide palomar y toda instancia LP-AMO-infactible con
  certificado portátil poly; **falla** en 3-SAT y paridad (Thm 3). Medida: infactibilidad del
  LP-AMO (equivalente a que `x=1/2`/`x=1/n` no sobreviva).
- **Síntesis honesta:** cada transformación tiene una **clase demostrada** y una **frontera
  demostrada**. La **unión** (cociente ∪ GF2 ∪ Horn-renombrado ∪ Farkas-AMO) decide
  estrictamente más que cualquiera sola, pero **no** cubre coNP: el 3-SAT UNSAT al umbral queda
  fuera de todos los certificados cortos conocidos y exige búsqueda con cotas inferiores
  exponenciales (resolución: Haken 1985). La medida que controla el **total de nodos** de la
  búsqueda no es la profundidad ni el tamaño del backdoor por sí solos (lo confirma el conteo de
  nodos del palomar: 1,5,23,119,512+), sino la existencia de un certificado corto en algún
  sistema de prueba — y para PHP ese sistema es planos de corte/Farkas, no resolución.

## 8. Comparación con baseline justo

- **Palomar.** DPLL reparado (mi baseline R01): decisiones 1,5,23,119,719 (crecimiento
  exponencial, coherente con Haken). motor12: nodos 1,5,23,119 y **UNKNOWN** en h=6 bajo tope
  512. Farkas: certificado verificado en ≤13 ms para todos. El baseline **concluye** las 3-CNF
  que motor12 deja UNKNOWN (es presupuesto, no dureza).
- **Tseitin.** motor12 (GF2) decide en ms; Farkas no puede (demostrado). Baseline por resolución
  sufriría crecimiento exponencial en expansores (Urquhart 1987) — no ejecutado a gran escala.

## 9. Qué NO pude verificar / líneas pendientes

- **No ejecutado:** resolución/DPLL sobre Tseitin de expansores a gran escala (solo cité la cota
  de Urquhart); 3-CNF n=40,60 solo con baseline, no con oráculo bruto (inviable > n=24).
- **No auditado exhaustivamente:** §6 `obstrucciones.py` (empaquetamiento + dual LP) más allá de
  su uso en rutas; `selector_cert.py` y `adicionales.py` se leyeron pero no se sometieron a banco
  propio; la API completa de V8 (solo el defecto de duplicados).
- **Detección de cliques AMO:** mi partición voraz es poly pero puede no ser óptima; el reclamo
  poly es para la clase donde la estructura AMO está expuesta por la codificación (palomar
  estándar, codificadores AMO-conscientes). No afirmo detección óptima de cliques en general.
- **Pendiente:** extender el certificado portátil a cortes de planos de corte de rango 1
  generales (Gomory–Chvátal exactos) y estudiar su combinación con GF(2) como un único objeto
  verificable; cota FPT por `backdoor-depth` para la ruta de búsqueda.

## 10. Reproducibilidad y constantes

- Semillas: cociente 20261205; V8 8812026; modular 404; occ 5151; horn 2024; soundness 9001;
  3-SAT límite 4267; banco 42673.
- Dependencias: Python 3.11 estándar + `sympy` 1.14 (solo §4 SNF). Todo lo demás, biblioteca
  estándar y aritmética `fractions.Fraction` (sin punto flotante en los certificados).
- Ver `REPRODUCIBILITY.md` para los comandos exactos y `MANIFIESTO_SHA256.txt` para los hashes.

## 11. Declaración de honestidad (constantes de la misión)

No consulté avances de otras ramas durante esta ronda. No confundí algoritmo especializado con
solución universal (Thm 3 lo demuestra). No confundí ausencia de solución con UNSAT (los UNKNOWN
se reportan como tales). **No inventé resultados, pruebas ni referencias** (todo número proviene
de un script ejecutado y verificable; toda cita es primaria). Investigué tanto P=NP como P≠NP sin
favorecer conclusión. Busqué activamente contraejemplos a mis propias propuestas y encontré dos
(el ejemplo del triángulo y la frontera 3-SAT), que conservo. Prefiero esta refutación rigurosa
de la universalidad a cualquier cantidad de resultados positivos.

**Conclusión:** V12 es un cuerpo honesto y correcto en lo auditado, sin pretensión de P=NP; su
único hueco declarado (certificado UNSAT portátil) queda cubierto para una clase precisa por la
contribución de esta ronda, cuya frontera también queda demostrada. El problema P vs NP sigue
abierto; esta rama aporta herramientas con garantías y límites claros, no una solución.
