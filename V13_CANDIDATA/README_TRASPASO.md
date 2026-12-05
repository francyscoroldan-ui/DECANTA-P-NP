# DECANTA V13 candidata y traspaso de publicación

Contiene los ZIP originales congelados de V12, ChatGPT R02 y Claude R02, el TXT completo V12, las nuevas fuentes de integración y sus logs. No incluye los ZIP R02 de las otras cuatro ramas porque no se recibieron. V11 histórico está ya en el repositorio público; su corte se conserva dentro del maestro histórico entregado antes al usuario. Los originales no se modifican. No publicar como una demostración de P=NP.

## Ejecutar
Desde el directorio `v13/`, extraer `../originales/DECANTA_V12_CORTE_COMUN_R02.zip` en `../v12/`. Con Python 3, usar `PYTHONPATH=../v12:../v12/v11:../v12/r01 python validar13.py` (Linux/macOS; en Windows ajustar separador de rutas). También se puede ejecutar desde la raíz `python reproducir.py`, que extrae V12 en un directorio temporal y configura las rutas de forma portable. No exige instalar paquetes adicionales para esta validación. Las auditorías completas de Claude tienen instrucciones propias y algunas necesitan SymPy. Los hashes del manifiesto se verifican desde la raíz extraída con `sha256sum -c MANIFIESTO_SHA256.txt`.

## Estado
Candidata validada por ChatGPT en los controles de `v13/validacion13.log`, todavía pendiente de auditoría independiente e integración final. No es un corte V13 final. Claude debe revisar y publicar siguiendo `ENCARGO_CLAUDE.md`. No modificar V11 ni V12; publicar fuentes extraídas en rutas accesibles, ZIP originales y manifiestos.
