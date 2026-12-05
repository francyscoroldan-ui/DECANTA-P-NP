# DECANTA — corte común V11 para investigación independiente
Fecha del corte: 5 de diciembre de 2026 (Chile).
Iniciador de la investigación: José Francisco Roldán García. Desarrollo asistido por ChatGPT; no se reclama prioridad científica sobre métodos conocidos.
Estado: investigación exploratoria de P versus NP. No existe aquí una demostración de P=NP ni de P≠NP.

## Para empezar
1. Entregar a cada IA el mismo ZIP maestro, o el dossier de lectura único si su límite de archivos impide abrir el ZIP. No incluir avances nuevos de otras ramas.
2. Leer 01_MISION_INDEPENDIENTE.md, 02_HISTORIA_Y_ESTADO.md y 03_INDICE_EVIDENCIA.md.
3. Leer los informes originales de V7, V8, V9, V10, falsación y V11 (copiados a 04_INFORMES_ORIGINALES/ sin modificar contenido). Consultar los originales comprimidos para código, datos, logs y comandos de reproducción.
4. Trabajar en una rama nueva propia; conservar intacto el punto de partida. No depender del criterio del autor. El objetivo es investigar y refutar, no confirmar.
5. Entregar el informe independiente y cambios de código/experimentos conforme a la misión. No circular los informes entre IAs hasta cerrar la primera ronda.

El maestro contiene los 16 ZIP históricos recuperados por nombre DECANTA/DECANTAR, incluyendo ramas RSA y auditoría. Los ZIP originales conservan bytes y se comprobaron con CRC; el manifiesto SHA-256 permite identificar el conjunto exacto. Algunos anidan versiones históricas para reproducción: se mantienen porque son evidencia original, no nuevos experimentos. Las pruebas históricas se describen según sus informes y datos; esta recopilación no implica haberlas reejecutado todas. No hay garantía de recuperar trabajo no archivado o mensajes intermedios. El dossier textual transcribe todos los README y documentos matemáticos/de auditoría originales seleccionados, además de esta síntesis. No reemplaza el código ni los JSON cuando se auditan resultados.

## Comprobación del corte
Desde la carpeta raíz del ZIP extraído, ejecutar `python verificar_corte.py` (Python 3.10+ estándar). Verifica SHA-256 y CRC de los 16 originales. No ejecuta código histórico. Verificar dependencias y revisar fuentes antes de correr cada experimento.
