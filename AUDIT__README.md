# Reproducción de la auditoría
Python 3.10+ (biblioteca estándar); no se necesitan claves reales ni servicios.
1. Extraer este ZIP. Extraer el ZIP de V10 incluido en el mismo directorio que decanta_falsacion/ para obtener decanta_v10/.
2. Ejecutar python decanta_falsacion/falsar.py
3. Ejecutar python decanta_falsacion/falsar_historico.py
4. Ejecutar python decanta_falsacion/contraste_velocidad.py
Los logs originales y resultados JSON están incluidos. Los presupuestos y medidas de velocidad varían según máquina/carga. Las aserciones comprueban los conteos de pequeños casos, lenguajes, testigos y contraejemplos. El caso duplicados se informa como fallo deliberado de V8. El ZIP de V10 original no ha sido modificado. Leer AUDITORIA_MATEMATICA.md para alcance y demostraciones.
