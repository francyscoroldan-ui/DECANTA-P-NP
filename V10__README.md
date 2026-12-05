# DECANTA V10

Investigación experimental. Python 3.10+ sin paquetes externos. Trabajar dentro de esta carpeta.

Ejecutar:
    python validar.py
    python escala.py
    python validar_cuadraticas.py
    python escala_cuadraticas.py
    python medir_consulta.py
    python validar_puerta.py
    python validar_motor.py
    python productos.py

Cada prueba produce un JSON de resultados (los incluidos corresponden a las ejecuciones de esta versión). Los tiempos dependen del equipo. Los scripts contienen aserciones que contrastan testigos, conteos y, cuando corresponde, minimalidad.

Entrada del motor: motor10.solve(n, ps, seconds=8, cap=250000); ps es una colección de frozenset de máscaras de monomios. Máscara 0 representa 1; 1<<i representa x_i. Cada conjunto de monomios es un XOR y debe evaluar a cero. Devuelve ((conteo, testigo), estadísticas), o eleva Budget si agota recursos. Ejemplo: solve(2, [frozenset({0,3})]) impone x0*x1+1=0 y devuelve conteo 1 y testigo (1,1). Los límites de recursos no son tiempos estrictos.

BASE_MATEMATICA_V10.md contiene demostraciones, condiciones suficientes y limitaciones. El archivo ZIP de V9 se incluye como historial (incluye versiones previas); no hace falta extraerlo para ejecutar V10.
