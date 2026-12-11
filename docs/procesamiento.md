# Procesamiento local de datos

Etapa 3, iniciada el 10 de diciembre de 2026. Los módulos activos están en `src/bolivar_en_cifras/procesamiento/`; se derivaron de los auxiliares preservados en `archivo_versiones/fuentes_drive/codigo/`, que se conservan intactos.

## Entradas y salidas

- `entrada(tema)` lee `datos/datos_crudos/<tema>/`. `BEC_ENTRADA_<TEMA>` permite indicar otra carpeta de insumos explícitamente.
- `archivo_entrada(tema, nombre)` prefiere el original preservado. Si no existe, busca el archivo de trabajo en intermedios y descargas, en ese orden.
- `salida(tema)` escribe en `.trabajo_datos/procesados/<tema>/`.
- `descargas(tema)` e `intermedio(tema)` separan nuevas descargas e insumos generados del archivo original.
- `BEC_TRABAJO_DATOS` permite usar una carpeta externa o una ubicación dentro de `.trabajo_datos/`. Se rechazan ubicaciones que puedan sobrescribir las carpetas versionadas del proyecto.
- `BEC_DIMENSIONES` selecciona una carpeta de dimensiones explícita; por defecto se utiliza `datos/datos_procesados/dimensiones/`.

Las funciones de rutas no crean carpetas ni ejecutan procesos al importarse. `.trabajo_datos/` queda excluida de Git. Los HTML aprobados y los CSV procesados de referencia se conservan.

## Módulos compartidos

`config.py` define las rutas anteriores. `dim_municipios.py` conserva la tabla y los alias de los 46 municipios del auxiliar histórico. `dimensiones.py` conserva las traducciones de nombres a códigos, los alias, los meses y la validación de llaves del auxiliar histórico.

La dimensión territorial se lee de la tabla local vigente, preservando ceros iniciales, niveles y pertenencias territoriales. Esta etapa no consulta la DIVIPOLA por red ni redefine la geografía. Las funciones de exportación escriben copias de trabajo.

## Primer proceso adaptado: PIB

Desde la raíz del repositorio:

```powershell
uv run --locked python -X utf8 codigo/pib/pib.py
uv run --locked pytest pruebas/test_procesamiento.py -q
```

Insumos: `datos/datos_crudos/pib/2025_dane_pib-departamental-totaldep.xlsx` y `2025_dane_pib-departamental-activecono.xlsx`. El proceso conserva los cálculos y la selección de cuadros del script existente.

| Tabla reproducida | Filas |
|---|---:|
| `pib_bolivar.csv` | 189 |
| `tasa_crecimiento.csv` | 180 |
| `act_economica.csv` | 315 |
| `tasa_act_economica.csv` | 2.400 |
| `tabla_actividades.csv` | 15 |
| `per_capita.csv` | 693 |

Las seis tablas coinciden con las referencias de `datos/datos_procesados/pib/` en filas, columnas y contenido, con tolerancia numérica relativa y absoluta de `1e-10`. La prueba vuelve a ejecutar el proceso desde una carpeta temporal distinta, verifica las tablas y comprueba las huellas de los anexos antes y después.

Esto verifica la reproducción de las tablas locales. No constituye una nueva aprobación estadística ni actualiza los anexos oficiales.

## Extensión a los demás indicadores

Se adaptaron los 24 módulos de descarga y transformación que dependían de auxiliares antiguos, más el validador GEIH y el prototipo histórico de Comercio exterior. El verificador del inventario registra 26 scripts con imports del paquete activo, cero imports de los auxiliares antiguos y cero literales de rutas personales. Los cálculos existentes se conservan.

| Proceso | Comando desde la raíz | Resultado de la revisión |
|---|---|---|
| PIB | `uv run --locked python -X utf8 codigo/pib/pib.py` | Seis tablas iguales a las referencias. |
| Finanzas públicas | `uv run --locked python -X utf8 codigo/finanzas_publicas/finanzas_publicas.py` | Una tabla, 1.254 filas, igual a la referencia. |
| Pobreza | `uv run --locked python -X utf8 codigo/pobreza/pobreza.py` | Dos tablas, 830 y 20 filas, iguales a las referencias. |
| Mercado laboral, tasas | `uv run --locked python -X utf8 codigo/mercado_laboral/mercado_laboral.py` | Tres tablas de 96 filas, iguales a las referencias. |
| Demografía, proceso base | `uv run --locked python -X utf8 codigo/demografia/demografia.py` | Cuatro tablas de 414, 8.280, 322 y 322 filas, iguales a las referencias. |
| Comercio exterior | `uv run --locked python -X utf8 codigo/comercio_exterior/comercio_exterior.py` | Ejecutado: 104.383 filas de exportaciones y 305.307 de importaciones; conciliación completa pendiente. |
| Seguridad, parser histórico | `uv run --locked python -X utf8 codigo/seguridad/seguridad.py` | Ejecutado con las tres instantáneas locales de 2025; no reproduce toda la cobertura del tablero. |

En la primera revisión, las **16 tablas de los primeros cinco procesos** se verifican automáticamente contra las referencias con tolerancia `1e-10`, desde salidas temporales y comprobando las huellas de sus insumos antes y después. La evidencia está en [procesamiento_etapa3.json](procesamiento_etapa3.json). La ejecución de Comercio exterior y Seguridad se documenta aparte y no se presenta como equivalencia con los aprobados.

La suite de esa revisión terminó con **33 pruebas aprobadas**; la recuperación posterior amplía el resultado a **36 pruebas y 35 tablas de siete procesos**, según el [informe actualizado](datos/localizacion_fuentes_2026-12-10.md). Se observaron dos avisos de pandas sobre la futura selección del motor Excel; no son fallos de las pruebas. El entorno permanece fijado por `uv.lock`.

El procesamiento histórico de importaciones conserva la valoración CIF. La versión aprobada de Comercio exterior utiliza FOB−FOB mediante el detalle y la conversión preservados. La conexión entre ambas capas necesita conciliación antes de actualizar el tablero.

El proceso base de Demografía no reemplaza los importadores adicionales de mortalidad, causas ni cortes vitales posteriores. Las coincidencias de sus cuatro tablas no certifican la reconstrucción completa del contenido del HTML vigente.

## Descargas y nueva configuración

Los scripts `descargar_*.py` escriben en `.trabajo_datos/descargas/<tema>/` y los libros derivados, en `.trabajo_datos/intermedios/<tema>/`. No se ejecutaron descargas de nuevas publicaciones como parte de la reproducción local.

Una descarga reciente no sustituye automáticamente la fuente preservada. Para procesarla, configure `BEC_ENTRADA_<TEMA>` con una carpeta completa de insumos de ese proceso y documente su corte. Por ejemplo, para Educación, la carpeta debe contener los CSV MEN y una subcarpeta `sineb/` con los libros que corresponden a la misma entrega. El descargador MEN y el de SINEB utilizan respectivamente la raíz de descargas de Educación y su subcarpeta `sineb/`.

Para volver al procesamiento de las fuentes preservadas, retire la variable de entorno correspondiente. El directorio de trabajo puede configurarse así:

```powershell
$env:BEC_TRABAJO_DATOS = Join-Path $env:TEMP 'bec-procesamiento-revision'
uv run --locked python -X utf8 codigo/pib/pib.py
Remove-Item Env:BEC_TRABAJO_DATOS
```

Se preserva el histórico de nacimientos y defunciones al inicializar un libro de trabajo nuevo. La actualización de la hoja de pobreza conserva la hoja de servicios públicos; ambas condiciones tienen pruebas sin llamadas a la red.

## Insumos que impiden cerrar toda la reproducción

| Proceso | Pendiente comprobado | Configuración prevista |
|---|---|---|
| Educación completa | Resuelto: 16 libros SINEB recuperados; nueve tablas reproducidas junto con los CSV MEN locales. | Entrada local predeterminada. |
| Inflación y agro | Resuelto: ICA, EVA, abastecimiento y consultas manuales recuperados; diez tablas reproducidas. | Entrada local predeterminada de Inflación. |
| GEIH, Bloque 2 y cubos | 16 módulos anuales localizados (8,43 GB), sin descargar; factores 2022–2024 no localizados en las carpetas revisadas. Factor 2025 y complemento noviembre 2022 locales. | `RUTA_GEIH` con carpetas `MODULOS GEIH_<año>` y factores completos. |
| Comercio exterior | Extractos mensuales localizados hasta julio 2026 en importaciones y agosto en exportaciones, según nombres. Pendientes recuperación y conciliación FOB–FOB; DTA acumulados localizados insuficientes para julio. | Conservar el corte aprobado julio 2026 durante la conciliación. |

La evidencia de esta ampliación está en [localización de fuentes](datos/localizacion_fuentes_2026-12-10.md) y [verificación de las tablas](datos/verificacion_fuentes_recuperadas.json). `procesamiento_etapa3.json` conserva la instantánea histórica de las primeras 16 tablas. Para repetir las incorporaciones:

```powershell
uv run --locked python -X utf8 codigo/educacion/educacion.py
uv run --locked python -X utf8 codigo/costo_de_vida/inflacion.py
```

El [manifiesto de originales](datos/recuperacion_fuentes_2026-12-10.json), que carga `pruebas/test_procesamiento.py`, enumera los archivos y sus huellas. Es distinto del informe `verificacion_fuentes_recuperadas.json`, que contiene los resultados de las tablas; ambos están en `docs/datos/`. Las pruebas calculan tamaño y huellas por bloques de 1 MiB. SHA-256 es obligatorio; MD5 se conserva únicamente para cotejar el valor publicado en los metadatos de Drive (`usedforsecurity=False`). Los 80 archivos del manifiesto suman 149.079.448 bytes y el mayor ocupa 14.201.300 bytes. Los 8.428.091.344 bytes de GEIH corresponden a módulos pendientes y no forman parte de esa prueba.

La revisión del 11 de diciembre de 2026 confirmó que las dos copias de `imp_202407.csv` tienen igual tamaño, MD5 y SHA-256 según los metadatos de Drive. La evidencia está en `comercio.conciliacion_copias` del [catálogo de pendientes](datos/fuentes_pendientes_2026-12-10.json). Al incorporarlas se debe procesar una sola copia y conservar los dos IDs como procedencia. Esta equivalencia no cierra la descarga, la validación de registros ni la conciliación FOB–FOB.

La etapa 3 tiene resuelta la adaptación de módulos y rutas y la reproducción de siete procesos. Continúan la conciliación de Comercio exterior, la cobertura completa de Seguridad y la reconstrucción GEIH desde sus fuentes. No se modificaron las referencias procesadas ni los HTML aprobados.

La unificación de constructores HTML y la adaptación de los constructores archivados de Salud y Competitividad siguen en la etapa 4.
