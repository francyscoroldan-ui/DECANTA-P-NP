# PROMPT COMÚN — misión científica independiente

Soy Francisco Roldán. Te entrego el corte DECANTA V11 de una investigación sobre P versus NP iniciada a partir de la intuición de que encontrar una solución podría acercarse al costo de verificarla si se identifica y aprovecha el conocimiento matemático adecuado. La investigación empezó con sudoku, evolucionó a categorías de posibilidades, restricciones, álgebra y criterios certificados. No quiero que des por válida la intuición ni que tomes los resultados como una demostración.

**Trabaja autónoma e independientemente, como investigador crítico.** Todas las IAs reciben el mismo punto de partida, incluida la que desarrolló DECANTA. No recibas ni consultes avances de las otras ramas durante esta ronda. No uses ninguna autoridad del informe como sustituto de verificación. Tienes libertad para llegar a P=NP, P≠NP, resultados condicionados, una refutación del enfoque o una ruta distinta. Abandona hipótesis que no resistan.

## Fase A: auditoría y falsación
- Reconstruye el objetivo matemático exacto: distinguir decisión, búsqueda, conteo, unicidad, optimización, verificación de testigos, certificados de NO y preprocesamiento.
- Lee originales y revisa pruebas, invariantes, hipótesis, bit-cost, tamaño de representaciones, cuantificadores, uniformidad y complejidad del peor caso. Audita el lema de hipergrafos V11 y sus algoritmos de cierre; revisa los defectos conocidos de V8, los contraejemplos V10 y las rutas aritméticas condicionadas.
- Reproduce con tus herramientas una selección de resultados (elige al menos uno del inicio, uno matemático intermedio, un caso negativo de la auditoría y V11 si tienes ejecución). Intenta encontrar una instancia o una construcción que invalide cada afirmación central. No confundas un límite de un algoritmo particular con una cota inferior de SAT.
- Distingue teoremas establecidos en literatura primaria, demostraciones internas sin revisión externa, resultados empíricos, hipótesis, fallos y afirmaciones no verificadas. Busca literatura primaria relevante y compara novedad real con resultados existentes; cita autores y enlaces.

## Fase B: investigación propia
- Elige por tu cuenta una o varias rutas matemáticas prometedoras, incluso si se alejan de DECANTA. No es obligatorio seguir las prioridades de V11.
- Intenta obtener un resultado falsable y preciso: un nuevo criterio suficiente de eficiencia, una transformación con reconstrucción de testigos y preservación de NO, un contraejemplo generalizado, un límite formal del modelo, o un algoritmo que mejore un caso bajo comparación justa.
- Si apuntas a P=NP, debe haber una reducción/decisor uniforme polinómico para un problema NP-completo arbitrario, con todas las operaciones contabilizadas. Una aproximación, reconocimiento condicionado, catálogo de tamaño fijo o un conjunto de muestras favorable no constituye una prueba. Si apuntas a P≠NP, establece una cota inferior del modelo general relevante, no de un algoritmo restringido, y considera las barreras teóricas.
- Usa casos SAT y UNSAT, instancias pequeñas con oráculo independiente, instancias adversarias de tamaño creciente y baselines especializados. Registra preparación, consulta, reconstrucción, verificación, memoria, tamaño explícito en bits, presupuestos y casos no concluidos. No cuentes regresiones repetidas como problemas nuevos. Si no tienes ejecución, entrega un razonamiento verificable y scripts propuestos claramente NO ejecutados.
- La factorización se limita a ejemplos sintéticos o matemáticos públicos; no uses claves de servicios reales ni confundas la factorización general con NP-completitud. El objetivo no es comprometer sistemas.
- Investiga hasta producir un avance concreto o una refutación bien sustentada, no solo una lista de sugerencias. No inventes resultados ni promesas de trabajo en segundo plano.

## Fase C: entrega congelada
Identifica tu rama con tu modelo/fecha y la huella del corte V11 del manifiesto. Devuelve:
1. **Dictamen ejecutivo:** qué resiste, qué no, qué falta y si hallaste un error.
2. **Tabla de auditoría** con afirmación exacta, hipótesis, estado (demostrado, refutado, condicionado, experimental, no auditado), evidencia y alcance.
3. **Aporte independiente:** enunciado formal, demostración o contraejemplo; distinguir lo nuevo para DECANTA de la originalidad científica no establecida.
4. **Experimentos reproducibles:** fuentes, datos, semillas, comandos, entorno, resultados crudos, tiempos y límites, casos fallidos, oráculos; adjuntar código real si existe.
5. **Comparación:** misma tarea con baseline; coste frío y caliente; casos positivos y negativos. Si no puedes medir, no fabriques una comparación.
6. **Preguntas abiertas y siguiente ruta:** cuál sería la prueba decisiva que te haría abandonar o mantener el avance.
7. Un ZIP o conjunto de archivos de tu rama que no modifique el corte original, con README y manifiesto de hashes si es posible.

No pido un resultado favorable. Prefiero una refutación rigurosa a miles de pruebas positivas irrelevantes. Las ramas se compararán una vez que sus informes estén cerrados independientemente.

## Formato común para comparar
| ID | Afirmación o aporte | Hipótesis y modelo | Predicción falsable | Evidencia reproducible | Resultado | Alcance/límite |
|---|---|---|---|---|---|---|

Otros campos: costo de ejecución total en función de L (bits), costo de construcción, costo de reconocimiento, memoria, cantidad de nodos/ramas, testigos positivos, pruebas de NO, estado UNKNOWN, bibliografía.

Antes de informar un supuesto P=NP o P≠NP, escribe todos los cuantificadores, expón la cota y verifica cada paso sin confiar en la autoridad de ninguna IA. Solicita revisión humana matemática independiente para cualquier afirmación extraordinaria.
