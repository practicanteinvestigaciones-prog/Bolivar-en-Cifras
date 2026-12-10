# Inventario local de Google Drive

Inventario actualizado el 2 de diciembre de 2026 desde la carpeta compartida [Bolívar en cifras](https://drive.google.com/drive/folders/1cG7xg6m8xl88aJFD4U90o11YfA2kJDNo). Drive se consultó en modo de lectura; no se movió ni eliminó ningún archivo remoto.

## Ampliación verificada: 10 de diciembre de 2026

Se verificaron 80 insumos de SINEB, ICA, EVA, abastecimiento y consultas manuales, por tamaño y MD5 contra Drive y SHA256 local. Educación y Costo de vida reproducen sus 19 tablas. El [informe de recuperación](localizacion_fuentes_2026-12-10.md) y el [manifiesto](recuperacion_fuentes_2026-12-10.json) sustituyen los faltantes de estos conjuntos en el inventario anterior. No se afirma copia completa de Drive.

Los módulos GEIH anuales y extractos mensuales de comercio están localizados, sin materializar; factores departamentales GEIH 2022–2024 no localizados en las carpetas inspeccionadas. Consulte el [catálogo pendiente](fuentes_pendientes_2026-12-10.json).

## Organización local

- `datos/datos_crudos/<indicador>/`: archivos originales e intermedios.
- `datos/datos_procesados/<indicador>/`: tablas preparadas para tableros y análisis.
- `tableros/aprobados/` y `tableros/para_revision/`: HTML separados por estado.
- `codigo/`, `plantillas/` y `recursos/`: builders, plantillas y dependencias comunes.
- `archivo_versiones/`: fuentes antiguas, entregas recibidas y versiones sustituidas.
- `docs/indicadores/<indicador>/`: metodología, procedencia y bitácoras.

## Carpetas fuente

- [`Prototipo_web`](https://drive.google.com/drive/folders/1MAlRGz5XciRXHJ0VPpnC9gk8g752enaA): HTML, plantillas, builders y recursos.
- [`CSV_Indicadores`](https://drive.google.com/drive/folders/1oP4bHFYa02vh4MvWkcisofJ8FdJBqXKX): tablas procesadas.
- [`CSV_Indicadores_ORIGINAL`](https://drive.google.com/drive/folders/16amk6_fLgiuP-afbfwDfm086Kl1pYlm5): copias originales organizadas por indicador.
- [`Data_original`](https://drive.google.com/drive/folders/1BOXvwnALSi2bD5ABOzr-iAWNZpkFsG1C): libros y archivos fuente.
- [`CODE`](https://drive.google.com/drive/folders/16FSMm25Em8mAo5DVE7HfyE9wSlJ2uCJR): scripts de descarga y procesamiento.

## Copias locales

Están copiados los HTML aprobados y de revisión, los CSV procesados localizados y las fuentes descargadas, junto con sus scripts, plantillas y recursos. Se descargó y validó como XLSX el libro DANE de proyecciones poblacionales 2018–2042 (131.609.579 bytes). También se añadieron cinco archivos grandes de Comercio exterior: `ExpBol2018-2026.csv` (42.436.564 bytes), `ImpBol2018-2026.csv` (57.314.744), `ExpBol2018-2025.csv` (42.901.066), `ImpBol2018-2025.csv` (60.535.125) y `Fact_imp.csv` (19.736.361). Se comprobaron tamaños y encabezados.

Se descargaron los **125 archivos** de `CSV_Indicadores_ORIGINAL` (78 de los indicadores que ya estaban inventariados y 47 de Salud, Construcción, Dinámica e Industria) en `datos/datos_crudos/<indicador>/csv_indicadores_original/`, conservando las subcarpetas del Drive. Los originales se mantienen separados de las bases procesadas. Los tamaños de los 125 archivos coinciden con los metadatos del inventario, salvo el Google Sheet `defunciones`, exportado como `defunciones.xlsx` (15.107 bytes; libro XLSX válido).

También se descargaron los **100 archivos procesados** de `CSV_Indicadores` a `datos/datos_procesados/csv_indicadores_drive/`; los **45 archivos** de `Prototipo_web` y los **98 archivos** de `CODE` se guardaron como copias de referencia en `archivo_versiones/fuentes_drive/`. Se preservó el árbol de carpetas y se cotejó el tamaño de cada archivo contra el inventario de Drive.

Para Seguridad y mercado laboral se copiaron otros **106 insumos** de `Data_original`: libros anuales de delitos, sus CSV de trabajo, fuentes históricas 2014–2025 y los archivos GEIH. Los dos ZIP de GEIH se pudieron abrir (33 y 6 elementos internos); los siete libros grandes de delitos 2020–2026 y los demás archivos de esta selección coinciden en tamaño con Drive.

Hay una excepción de formato en los originales: `datos/datos_crudos/comercio_exterior/csv_indicadores_original/Exportaciones/arancel.xlsx` pesa lo mismo que Drive, pero sus bytes son texto CSV y el encabezado es `producto_name_exp,id_producto_exp`; se conservó sin modificar y se debe cotejar con el propietario antes de usarlo como Excel.

## Descargas pendientes

Pendientes de descarga o cotejo:

- La carpeta completa `Data_original` contiene 895 archivos (aprox. 2,02 GB). Se descargaron de allí los insumos de Seguridad y mercado laboral indicados arriba y se cotejaron las fuentes locales principales de los tableros; no se hizo una copia indiscriminada de sus anexos de Salud, Vacunación, Construcción y otros temas que no alimentan los tableros activos o en revisión de esta entrega.
- No se copiaron las otras carpetas raíz de Drive (`OneDrive_2026-10-07`, `_archivo_borradores`, `Prototipo_shiny`, `Reuniones`, `Asistente`, `Diccionario`, `GLOSARIO` y `Documentación`). No forman parte del paquete de tableros/código/datos de esta entrega y deben revisarse por separado si también se quieren archivar.

Los tableros actuales conservan los datos que muestran embebidos. Las copias de Drive se guardaron como fuentes de referencia y no sustituyen automáticamente los datos que usa cada tablero. Antes de reemplazar una fuente procesada, compara archivo, esquema y contenido con la versión usada por el tablero y registra el resultado en su bitácora.
