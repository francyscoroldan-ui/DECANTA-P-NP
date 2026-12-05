# Rama independiente DECANTA — revisor Claude (Opus), 2026-12-05

Entrega congelada de la ronda independiente sobre el corte común **DECANTA V11**
(huella del ZIP V11 interno `59d8…3274e`; integridad de los 16 originales confirmada con
`verificar_corte.py`). No consulté otras ramas ni al autor. No modifiqué el corte original.

**Veredicto en una línea:** el corpus es correcto y honesto, sin afirmación de P=NP; su lema
central es correcto (pero no novedoso) y su motor es sólido; aporto teoremas incondicionales que
muestran *dónde* vive la dificultad para este enfoque (automatización/reconocimiento), no un
avance hacia P=NP ni una prueba de P≠NP.

Léase **`INFORME_INDEPENDIENTE.md`** (documento principal). Código y datos reproducibles aquí;
hashes en `MANIFIESTO_SHA256.txt`.

## Cómo reproducir

```
python3 -I verify_lemma.py          # lema de obstrucción: 0 contraejemplos (aridad <=3,4)
python3 -I verify_arith.py          # teorema aritmético V7: 297466 casos, 0 fallos
python3    backdoor_lower_bound.py  # Teorema 1 (usa el solve() de V11 original)
python3    theorem2_backdoor_nphard.py  # Teorema 2 (backdoor = vertex cover)
python3 -I siggers.py               # detector Siggers/Taylor (dicotomía Bulatov-Zhuk)
python3 -I proof_complexity.py      # PHP (DPLL=n!-1) y Tseitin (DPLL vs Gauss GF(2))
python3    verify_energy.py         # motor de energía V11 vs fuerza bruta
python3    baseline.py              # comparación V11 (sólido/incompleto) vs DPLL completo
```
Requisitos: Python 3.10+ y numpy. Los scripts con `-I` son autocontenidos; los demás añaden al
`sys.path` el V11 original (ruta embebida) y lo usan **sin modificarlo**.

## Tabla de aportes (formato común)

| ID | Aporte | Hipótesis y modelo | Predicción falsable | Evidencia reproducible | Resultado | Alcance/límite |
|---|---|---|---|---|---|---|
| T1 | Backdoor fuerte local mínimo de EO_m es Θ(n): m (mayoría/xor), 2m (Horn/dual‑Horn) | f idempotente; relaciones explícitas; lema A1 | Si algún orden/clase diera backdoor o(n) en EO_m, T1 es falso | `backdoor_lower_bound.py` (m hasta 128) | **Demostrado + verificado**; V11 da UNKNOWN m>k (k=4 por defecto → m≥5) | Refuta el motor homogéneo de V11, **no** P=NP; EO_m trivialmente SAT |
| T2 | Backdoor mínimo a Horn = cubrimiento mínimo por vértices (NP‑difícil) | lema A1; reducción desde Vertex Cover | Un grafo con backdoor‑Horn ≠ VC falsaría la reducción | `theorem2_backdoor_nphard.py` (20 grafos) | **Demostrado + verificado** | Dureza con k en la entrada; para k fijo V11 es poly |
| S1 | «Existe término de Siggers» ⟺ «cerrado bajo una de {meet,join,mayoría,xor}» (booleano) | plantilla fija; idempotente; dicotomía | Una relación booleana con una cosa y no la otra lo falsaría | `siggers.py` (273 relaciones) | **Acuerdo exhaustivo (0 discrepancias)** | Solo booleano; `zero`/`one` no son Taylor (matiz) |
| S2 | Detector Siggers decide tractabilidad de plantillas no booleanas (3‑COL, afín ℤ₃, orden) | dicotomía Bulatov–Zhuk | Un veredicto Siggers que contradiga la complejidad conocida | `siggers.py` (dominio 3) | **Correcto** (3‑COL sin Siggers = NP‑completo) | No da P=NP: plantilla fija; backdoor Θ(n) por T1 |
| P1 | DPLL sobre PHP(n+1→n) hace n!−1 decisiones (crecimiento factorial) | resolución‑árbol | Un DPLL con crecimiento polinómico en PHP lo falsaría | `proof_complexity.py` | **Observado incondicional** (Haken 1985) | Cota del método resolución, no de P≠NP |
| P2 | Tseitin: duro para DPLL, trivial por Gauss GF(2) | — | Un DPLL polinómico o un GF(2) exponencial lo falsaría | `proof_complexity.py` | **Confirmado** | Muestra que las cotas de resolución **no** refutan a DECANTA |
| V1 | Reproducción del bug de conteo de V8 | filas duplicadas | — | §4 del informe; código V8 original | **Confirmado** | Solo conteo; decisión/testigo correctos |

## Archivos

- `INFORME_INDEPENDIENTE.md` — informe científico (dictamen, auditoría, teoremas, experimentos,
  comparación, preguntas abiertas, fuentes).
- `verify_lemma.py`, `verify_arith.py`, `verify_energy.py` — verificaciones independientes.
- `backdoor_lower_bound.py`, `theorem2_backdoor_nphard.py` — Teoremas 1 y 2.
- `siggers.py` — detector de Siggers/Taylor.
- `proof_complexity.py` — experimentos de complejidad de pruebas (PHP, Tseitin) + Gauss GF(2).
- `baseline.py` — comparación justa con DPLL completo + oráculo.
- `MANIFIESTO_SHA256.txt` — hashes de esta rama.
```
```
