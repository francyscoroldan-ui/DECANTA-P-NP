# Decanta RSA — exploración controlada
Fecha local: 2026-12-04 (Chile).

Esta es una rama experimental independiente, inspirada en el método adaptativo de Decanta; no pretende ser el motor CSP de Decanta V4. Se generan claves sintéticas pequeñas para estudiar la diferencia entre resolver y verificar. No se utilizan claves externas ni se pretende romper RSA real.

## Reproducción
Python 3.12.16 y SymPy. Ejecutar `python experimento_rsa.py` en el directorio extraído. Semilla 20261204. Todos los tiempos son microsegundos; los resultados se sobrescriben al repetir. Las mediciones pueden variar con el equipo y la carga.

## Diseño
- 110 semiprimos de 24 a 128 bits (5 con primos independientes y 5 con primos muy cercanos en cada uno de 11 tamaños).
- Cada algoritmo recibe solo N=pq, no los factores conocidos por el evaluador ni la condición de generación. Primero prueba hasta 256 pasos con diferencia de cuadrados (Fermat); después usa Pollard rho variante Brent, con un presupuesto total aproximado de 0,6 s.
- Se verifica que los factores recuperados coincidan con los de generación, que multipliquen a N y que ambos sean primos. Se verifica además una ronda RSA sin relleno (E=65537, exclusivamente educativa).
- Verificación de producto y verificación completa con primalidad se cronometran por separado. Se registran tiempo de reloj y CPU. La generación de pruebas se excluye de ambos. Los tiempos de resolución son individuales y los de verificación corresponden a lotes; hay sobrecostes distintos de Python y cronómetro.
- El índice aparte contiene los productos de todos los pares de 512 primos sintéticos de 20 bits distintos. Se mide construirlo (~37,4 ms) y el tamaño aproximado de sus estructuras Python (~16,8 MB en decimal), no toda la memoria del proceso. Las 2.000 consultas se eligen después de construirlo y sus tiempos se promedian. Comparación de acceso y recuperación con igualdad de factores frente a verificación de producto. Las 50 consultas externas al dominio dan un fallo de catálogo y pasan al algoritmo general.
- Datos crudos en los dos JSON.

## Resultados
95/110 casos resueltos; 55/55 con primos cercanos, 40/55 con primos independientes. Independientes: 5/5 hasta 80 bits inclusive, 0/5 en cada uno de 96, 112 y 128 bits dentro del límite temporal. Los 95 casos resueltos completan el descifrado de prueba.
El catálogo almacena 130.816 entradas, con consulta media 0,171 us y verificación media 0,075 us (~2,27x). No generaliza a los números ausentes (50/50 ausentes de prueba, 50/50 resueltos por el algoritmo general dentro del presupuesto).
Los casos con primos adrede muy próximos favorecen Fermat. La muestra es pequeña y no es representativa de claves criptográficas reales. Los fallos por tiempo no prueban imposibilidad. El experimento no establece P=NP ni una equivalencia entre factorizar y resolver todos los problemas de NP.
