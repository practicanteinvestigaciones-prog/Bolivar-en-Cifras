# Recuperación y localización de fuentes — 10 de diciembre de 2026

Se verificaron **80 archivos originales, 149.079.448 bytes**, contra el tamaño y MD5 de Drive; se registró SHA256 local. El total cuenta rutas de originales, incluidos los nombres distintos con contenido idéntico explicados más abajo. Las copias existentes idénticas se reutilizaron y los nombres originales requeridos por los procesos se conservaron sin reemplazar archivos. Drive se consultó en lectura.

## Recuperado y reproducido

| Conjunto | Archivos verificados | Resultado y corte observado |
|---|---:|---|
| SINEB | 16 | Educación genera nueve tablas iguales a las referencias. MEN 2014–2025; SINEB 2015–2025; Saber 11 2016–2025. |
| ICA | 50 | 49 libros y su índice, 2019–2026; la serie reproducida de Aves termina en 2025 y las demás especies en 2026. |
| EVA y abastecimiento | 2 | EVA 2019–2025; abastecimiento hasta septiembre de 2026. |
| Consultas manuales de inflación | 12 | IPC y precios Bazurto hasta agosto de 2026. Se conservan también los archivos de documentación y la consulta vacía histórica que omite el parser. |

El proceso `codigo/costo_de_vida/inflacion.py` genera diez tablas iguales a las referencias. Se mantienen sus transformaciones y unidades existentes. Las salidas están en `.trabajo_datos/procesados/`, sin sustituir referencias ni aprobados. Las fechas de modificación de Drive y los nombres de descarga no se interpretan como nuevos cortes estadísticos oficiales.

Los **19 resultados nuevos**, más los 16 anteriores, suman **35 tablas de siete procesos** reproducidas con tolerancia relativa y absoluta `1e-10`. La suite completa termina con **36 pruebas aprobadas**, incluidos control de huellas y ejecución aislada; hay dos avisos de pandas sobre el futuro motor Excel. Esta comprobación no sustituye una auditoría estadística de fuentes oficiales.

## GEIH: localizado y pendiente

Se localizaron los cuatro módulos requeridos por año de 2022 a 2025: Ocupados, Características, Fuerza de trabajo y No ocupados. Son **16 DTA, 8.428.091.344 bytes**, aún sin descargar ni verificar por contenido. La cobertura anual nominal de sus nombres necesita validación por mes. Los cuatro módulos de 2024 tienen MD5 idéntico entre las dos copias inspeccionadas.

El factor departamental **2025 ya está local**, en `Factor expansion departamental 2025.zip`, miembro `DTA/TOTAL_25.DTA`: se verificaron las variables DIRECTORIO, SECUENCIA_P, ORDEN, MES, DPTO y FEX_DPTO. El complemento de noviembre de 2022 no sustituye los módulos anuales.

Los **factores departamentales de 2022, 2023 y 2024 no se localizaron en las carpetas inspeccionadas**. Esto no acredita su ausencia en todo Drive. El siguiente trabajo es ubicarlos, materializar los 16 módulos y conciliar meses, llaves y expansión antes de reconstruir cubos y cesantes. Los cubos ya preservados no reemplazan estas fuentes.

## Comercio exterior: corte y alternativa localizada

El JSON del tablero aprobado declara **2018 a julio de 2026** (`ultimo=2026`, `corte=7`). Los DTA acumulados localizados llegan a junio para exportaciones y mayo para importaciones de 2026: por sí solos no cubren julio.

Se encontraron extractos CSV mensuales en [la caché original de comercio](https://drive.google.com/drive/folders/1HOlnUSjrLrXaPVcVydIpdFbUG3093g0M) y [su subcarpeta mensual](https://drive.google.com/drive/folders/1e1qXAs2RmiScsgW8m6Bl7GmnkAcDlbSw). Por nombre cubren importaciones enero de 2024–julio de 2026 y exportaciones enero de 2024–agosto de 2026. Estos archivos todavía requieren descarga, lectura y conciliación: no se presentan como cobertura comprobada por registros.

La vía siguiente es recuperar/consolidar esos extractos y conciliar la valoración **FOB–FOB** aprobada con el procesamiento histórico de importaciones CIF. No hace falta tratar julio como una fuente no localizada. Una auditoría desde las bases nacionales completas continúa pendiente.

## Evidencia y continuidad

- [Manifiesto de los 80 originales](recuperacion_fuentes_2026-12-10.json): rutas, IDs, enlaces estables, tamaños y huellas; sin enlaces temporales de descarga.
- [Resultados y cortes](verificacion_fuentes_recuperadas.json): filas y cobertura de las 19 tablas y revisión del factor 2025.
- [Catálogo de fuentes pendientes](fuentes_pendientes_2026-12-10.json): módulos GEIH y extractos de comercio localizados, con sus IDs y tamaños.
- [Guía de procesamiento](../procesamiento.md): comandos, configuración y límites de la etapa 3.

Los libros grandes de SINEB e ICA utilizan Git LFS. Los CSV y Markdown originales recuperados tienen `-text` para conservar exactamente sus bytes. Tras clonar se requiere `git lfs pull`.

## Aclaraciones verificadas el 11 de diciembre de 2026

- Los JSON de recuperación y verificación tienen funciones distintas: el primero es el manifiesto de originales que leen las pruebas y el segundo registra resultados y cortes. Las fechas de esta revisión y los cortes de 2025–2026 son coherentes con la fecha de trabajo.
- Las huellas se calculan por bloques de 1 MiB. MD5 permite cotejar metadatos de Drive, sin uso de seguridad; SHA-256 también se exige para cada original. El mayor de los 80 archivos ocupa 14.201.300 bytes. Los 8,43 GB de GEIH siguen fuera del manifiesto de recuperados.
- `censo-bufalo-202.xlsx` conserva el nombre original de Drive y del índice del ICA. Su fila en `datos/datos_crudos/inflacion/ica_censo/indice.csv` asigna explícitamente 2021; el procesamiento obtiene el año de esa columna, sin inferirlo del nombre.
- Los tres libros `equinos-caprinos-ovinos-censos-2020[-1|-2].xlsx` tienen contenido idéntico comprobado por SHA-256. El índice utiliza sus nombres para seleccionar, respectivamente, Equinos (sin sufijo), Ovinos (`-1`) y Caprinos (`-2`). Se conservan como originales; eliminarlos requiere adaptar antes las referencias del índice. El procesamiento descarta repeticiones por municipio, especie y año.
- Las dos copias de `imp_202407.csv`, con IDs `13lo7vyoVsc4fTa7KX2Xr77V5z3o0Ukxu` y `1EXsv6J6N1vcAGZ3nhpZi7n4qEyFErlim`, tienen igual tamaño, MD5 y SHA-256 en los metadatos actuales de Drive. La evidencia se añadió en `comercio.conciliacion_copias` del catálogo de pendientes. Se deben conservar ambos IDs y procesar una sola copia al materializarlas. La comprobación no incluyó descarga ni validación de registros y no resuelve la conciliación FOB–FOB.

Además de las fuentes anteriores, siguen pendientes la conciliación de Seguridad con toda la cobertura aprobada, los constructores de Salud y Competitividad (etapa 4), el paquete publicable (etapa 5) y la automatización (etapa 6).
