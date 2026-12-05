# DECANTA V7 — base matemática y combinación exhaustiva finita
Abrir BASE_MATEMATICA.md para resultados y demostraciones. Python 3.10+ (solo biblioteca estándar para las tres pruebas nuevas).
```bash
cd decanta_v7
python experimento.py
python aritmetica.py
python estructura.py
# Opcional: descomprimir el archivo V4 histórico y compilar:
# make -C RUTA/experimento_decanta_v4 libdecanta.so
# python regresion_v4.py RUTA/experimento_decanta_v4
```
Los resultados JSON se escriben en el directorio de los scripts. Los logs contienen las ejecuciones realizadas. En `resultados_csp.json`, la cifra `us` incluye construcción de tablas de soporte, filtros, descomposición y backend; `join_us` es preparación previa de joins de la raíz (no sumada al tiempo de cada ruta). `width` es un indicador del máximo local de variables de eliminación por subresolución, sumado al agregar subcomponentes; no es el ancho del grafo global. `cells` y `checks` son unidades algorítmicas distintas y no se suman como si fueran tiempo. Cada estrategia tiene conteo exacto validado independientemente. El código de MDD deriva directamente de V6. El repositorio de experimentos contiene los archivos históricos previamente producidos para los kernels no reejecutados esta vez; descomprimir por separado y seguir sus README. Esos datos son evidencia previa, no pruebas nuevas de V7. No hay conexión a servicios reales ni uso de claves de terceros.
