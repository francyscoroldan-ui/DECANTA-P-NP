# DECANTA — nota final de investigación: caso de seis partes de Ryser
Fecha: 2026-12-05. Resultado parcial, no reclamo de prioridad ni solución completa.

La conjetura general tiene contraejemplos reportados en septiembre de 2026 por OpenAI, para órdenes grandes. No trasladarlos al caso r=6. Fuentes consultadas: https://github.com/openai/math/tree/main/preprints/A-Counterexample-to-Rysers-Covering-Conjecture-September-23-2026 ; https://github.com/openai/math/tree/main/preprints/Balanced-Counterexamples-to-Rysers-Conjecture-at-Prime-Orders-September-27-2026 . No encontré solución específica del caso r=6, nu=1 en las fuentes revisadas.

## Proposición
Un hipergrafo 6-partito, 6-uniforme, intersectante, con a lo sumo 17 aristas tiene transversal de tamaño a lo sumo 5. Si existiera contraejemplo con 18 aristas, su grado máximo sería exactamente 5.

## Demostración
Sea m el número de aristas y supongamos tau(H)>=6. Cada parte, restringida a vértices no aislados, es un transversal; tiene >=6 vértices. Eliminar todas las aristas incidentes a un vértice v de grado d(v) deja un hipergrafo intersectante cuyo transversal mínimo es >=5, pues añadir v cubre todas las aristas eliminadas. El resultado publicado f(6)=13 (https://arxiv.org/abs/1409.4938 y https://arxiv.org/abs/1409.4833) implica que ese residual tiene al menos 13 aristas. Si el residual tuviese tau>5, borrar aristas una a una hasta tau=5 justifica aplicar la definición de f(6) (cada borrado reduce tau en a lo sumo uno). Así d(v)<=m-13, y m>=14. 

En cada parte los grados positivos suman m, cada uno <=d=m-13 y hay >=6. El número de pares de aristas que se encuentran en esa parte es exactamente la suma de binomios C(d(v),2). Como todo par de aristas se intersecta en al menos una parte, C(m,2)<=6 P(m,d), donde P es el máximo de esa suma sobre particiones de m en >=6 sumandos positivos <=d. P se puede obtener por enumeración de particiones enteras, o concentrando unidades por convexidad. La tabla exacta siguiente contradice la desigualdad para m=14..17 y para m=18 con d<=4. Para m=18, d<=5 por la reducción, por tanto cualquier contraejemplo de ese tamaño tendría grado máximo 5.

|m|d|P|6P|C(m,2)|
|---:|---:|---:|---:|---:|
|14|1|0|0|91|
|15|2|7|42|105|
|16|3|15|90|120|
|17|4|21|126|136|
|18|4|24|144|153|
|18|5|30|180|153|

La enumeración de particiones se ejecutó localmente para verificar la tabla. No se enumeraron todos los hipergrafos. La cota no descarta m>=18 y no se ha auditado exhaustivamente si ya aparece en la literatura. El resultado usa un teorema publicado, no es una prueba autónoma de f(6)=13.
